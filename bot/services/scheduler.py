"""
APScheduler сервіс для нагадувань.
LifeHub Bot v4.0

Відповідальність:
- Ранковий огляд (morning_time з user_settings)
- Вечірній підсумок (evening_time з user_settings)
- Нагадування звичок (reminder_time з goals)
- Нагадування задач (scheduled_time з tasks)
- Snooze (відкладені нагадування)
- Перепланування при зміні налаштувань

АРХІТЕКТУРА НАГАДУВАНЬ:
- Morning/evening: CronTrigger на конкретний час
- Habit/task reminders: CronTrigger(second=0) щохвилини перевіряє
  чи є звички/задачі з reminder_time == поточний HH:MM
  і надсилає нагадування для невиконаних

Бот працює для одного користувача (ADMIN_ID).
"""

import logging
from datetime import datetime, timedelta

from apscheduler.schedulers.asyncio import AsyncIOScheduler
from apscheduler.triggers.cron import CronTrigger
from apscheduler.triggers.date import DateTrigger

from bot.config import config
from bot.database import queries

logger = logging.getLogger(__name__)

# Глобальний екземпляр scheduler
scheduler: AsyncIOScheduler = None


def get_scheduler() -> AsyncIOScheduler:
    """Отримати scheduler instance."""
    global scheduler
    if scheduler is None:
        scheduler = AsyncIOScheduler(timezone=config.TIMEZONE)
    return scheduler


async def start_scheduler(bot) -> None:
    """
    Запуск scheduler та ініціалізація jobs для ADMIN_ID.
    Викликається з main.py при старті бота.
    """
    global scheduler
    scheduler = get_scheduler()
    
    user_id = config.ADMIN_ID
    if user_id:
        # Morning/evening review jobs + reminder checker
        await setup_user_jobs(user_id, bot)
        logger.info("🔔 Reminder checker запущено (щохвилини)")
    
    scheduler.start()
    logger.info("⏰ APScheduler запущено")
    
    # Логуємо всі активні jobs
    for job in scheduler.get_jobs():
        logger.info(f"  📋 Job: {job.name} | next: {job.next_run_time}")


async def stop_scheduler() -> None:
    """Зупинити scheduler."""
    global scheduler
    if scheduler and scheduler.running:
        scheduler.shutdown(wait=False)
        logger.info("⏰ APScheduler зупинено")


async def setup_user_jobs(user_id: int, bot) -> None:
    """
    Налаштувати/оновити morning/evening jobs для користувача.
    Видаляє старі → створює нові з актуальними налаштуваннями.
    """
    sched = get_scheduler()
    settings = await queries.get_user_settings(user_id)
    
    if not settings:
        return
    
    tz = settings.get('timezone', 'Europe/Berlin')
    morning_time = settings.get('morning_time')
    evening_time = settings.get('evening_time')
    
    # Видаляємо старі jobs для цього user
    _remove_user_jobs(user_id)
    
    # Ранковий огляд
    if morning_time:
        try:
            hour, minute = morning_time.split(":")
            sched.add_job(
                _run_morning_review,
                CronTrigger(hour=int(hour), minute=int(minute), timezone=tz),
                id=f"morning_{user_id}",
                args=[user_id, bot],
                replace_existing=True,
                name=f"Ранковий огляд ({morning_time})"
            )
            logger.info(f"🌅 Morning review: {morning_time} ({tz})")
        except Exception as e:
            logger.error(f"❌ Помилка ранкового job: {e}")
    
    # Вечірній підсумок
    if evening_time:
        try:
            hour, minute = evening_time.split(":")
            sched.add_job(
                _run_evening_summary,
                CronTrigger(hour=int(hour), minute=int(minute), timezone=tz),
                id=f"evening_{user_id}",
                args=[user_id, bot],
                replace_existing=True,
                name=f"Вечірній підсумок ({evening_time})"
            )
            logger.info(f"🌙 Evening summary: {evening_time} ({tz})")
        except Exception as e:
            logger.error(f"❌ Помилка вечірнього job: {e}")
    
    # Оновлюємо reminder checker з актуальним timezone
    try:
        sched.add_job(
            _check_reminders,
            CronTrigger(second=0, timezone=tz),
            id="reminder_checker",
            args=[user_id, bot],
            replace_existing=True,
            name="Перевірка нагадувань (щохвилини)"
        )
    except Exception as e:
        logger.error(f"❌ Помилка reminder checker: {e}")


def _remove_user_jobs(user_id: int) -> None:
    """Видалити morning/evening jobs для користувача."""
    sched = get_scheduler()
    
    for job_id in [f"morning_{user_id}", f"evening_{user_id}"]:
        try:
            sched.remove_job(job_id)
        except Exception:
            pass


# ╔════════════════════════════════════════════════════════════════════════════╗
# ║                     НАГАДУВАННЯ (ЩОХВИЛИННА ПЕРЕВІРКА)                       ║
# ╚════════════════════════════════════════════════════════════════════════════╝

async def _check_reminders(user_id: int, bot) -> None:
    """
    Щохвилинна перевірка нагадувань.
    
    Перевіряє:
    1. Звички з reminder_time == поточний HH:MM, не виконані сьогодні
    2. Задачі зі scheduled_time == поточний HH:MM, не виконані
    
    Використовує timezone з user_settings для визначення "зараз".
    """
    try:
        settings = await queries.get_user_settings(user_id)
        if not settings:
            return
        
        tz_name = settings.get('timezone', 'Europe/Berlin')
        
        # Визначаємо поточний час в timezone користувача
        try:
            from zoneinfo import ZoneInfo
        except ImportError:
            from backports.zoneinfo import ZoneInfo
        
        user_tz = ZoneInfo(tz_name)
        now = datetime.now(user_tz)
        current_time = now.strftime("%H:%M")
        
        # 1. Звички
        habits = await queries.get_habits_for_reminder(user_id, current_time)
        for habit in habits:
            await _send_habit_reminder(user_id, bot, habit)
        
        # 2. Задачі (one-time + recurring)
        tasks = await queries.get_tasks_for_reminder(user_id, current_time)
        for task in tasks:
            await _send_task_reminder(user_id, bot, task)
        
        # Debug log тільки коли є нагадування
        if habits or tasks:
            logger.info(
                f"🔔 [{current_time}] Знайдено: {len(habits)} звичок, {len(tasks)} задач"
            )
        
    except Exception as e:
        logger.error(f"❌ Помилка перевірки нагадувань: {e}")


async def _send_habit_reminder(user_id: int, bot, habit: dict) -> None:
    """Надіслати нагадування про звичку."""
    try:
        from aiogram.types import InlineKeyboardMarkup, InlineKeyboardButton
        from bot.locales import get_locale

        lang = await queries.get_user_language(user_id)
        locale = get_locale(lang)

        streak = habit.get('current_streak', 0)
        streak_text = f" 🔥{streak}" if streak > 0 else ""
        duration = habit.get('duration_minutes')
        duration_text = (
            f"\n{locale.TODAY['reminder_duration'].format(duration=duration)}"
            if duration else ""
        )

        text = (
            f"{locale.TODAY['reminder_title']}\n\n"
            f"✅ <b>{habit['title']}</b>{streak_text}{duration_text}\n\n"
            f"{locale.TODAY['reminder_habit_prompt']}"
        )

        keyboard = InlineKeyboardMarkup(inline_keyboard=[
            [
                InlineKeyboardButton(
                    text=locale.TODAY['reminder_done'],
                    callback_data=f"habit:done:{habit['id']}"
                ),
                InlineKeyboardButton(
                    text=locale.TODAY['reminder_skip'],
                    callback_data=f"habit:skip:{habit['id']}"
                )
            ],
            [
                InlineKeyboardButton(
                    text=locale.TODAY['reminder_snooze_15'],
                    callback_data=f"reminder:snooze:{habit['id']}:15"
                ),
                InlineKeyboardButton(
                    text=locale.TODAY['reminder_snooze_30'],
                    callback_data=f"reminder:snooze:{habit['id']}:30"
                )
            ]
        ])

        await bot.send_message(user_id, text, parse_mode="HTML", reply_markup=keyboard)
        logger.info(f"🔔 Reminder: habit «{habit['title']}» (user={user_id})")

    except Exception as e:
        logger.error(f"❌ Habit reminder error: {e}")


async def _send_task_reminder(user_id: int, bot, task: dict) -> None:
    """Надіслати нагадування про задачу (one-time або recurring)."""
    try:
        from aiogram.types import InlineKeyboardMarkup, InlineKeyboardButton
        from bot.locales import get_locale

        lang = await queries.get_user_language(user_id)
        locale = get_locale(lang)

        priority_icons = {
            0: "🔴", 1: "🟠", 2: "🟡", 3: "🟢",
            'urgent': "🔴", 'high': "🟠", 'medium': "🟡", 'low': "🟢"
        }
        p_icon = priority_icons.get(task.get('priority', 2), '🟡')

        is_recurring = task.get('is_recurring', 0)
        recurring_label = " 🔄" if is_recurring else ""

        text = (
            f"{locale.TODAY['reminder_title']}\n\n"
            f"{p_icon} <b>{task['title']}</b>{recurring_label}\n\n"
            f"{locale.TODAY['reminder_task_prompt']}"
        )

        task_id = task['id']
        if is_recurring:
            keyboard = InlineKeyboardMarkup(inline_keyboard=[
                [
                    InlineKeyboardButton(
                        text=locale.TODAY['reminder_done'],
                        callback_data=f"recurring:done:{task_id}"
                    ),
                    InlineKeyboardButton(
                        text=locale.TODAY['reminder_skip'],
                        callback_data=f"recurring:skip:{task_id}"
                    )
                ]
            ])
        else:
            keyboard = InlineKeyboardMarkup(inline_keyboard=[
                [
                    InlineKeyboardButton(
                        text=locale.TODAY['reminder_done'],
                        callback_data=f"task:done:{task_id}"
                    ),
                    InlineKeyboardButton(
                        text=locale.TODAY['reminder_details'],
                        callback_data=f"task:view:{task_id}"
                    )
                ]
            ])

        await bot.send_message(user_id, text, parse_mode="HTML", reply_markup=keyboard)
        logger.info(f"🔔 Reminder: task «{task['title']}»{'🔄' if is_recurring else ''} (user={user_id})")

    except Exception as e:
        logger.error(f"❌ Task reminder error: {e}")


# ╔════════════════════════════════════════════════════════════════════════════╗
# ║                         MORNING / EVENING                                    ║
# ╚════════════════════════════════════════════════════════════════════════════╝

async def _run_morning_review(user_id: int, bot) -> None:
    """Wrapper для ранкового огляду з обробкою помилок."""
    try:
        from bot.handlers.today import send_morning_review
        await send_morning_review(user_id, bot)
        logger.info(f"🌅 Ранковий огляд надіслано (user={user_id})")
    except Exception as e:
        logger.error(f"❌ Помилка ранкового огляду: {e}")


async def _run_evening_summary(user_id: int, bot) -> None:
    """Wrapper для вечірнього підсумку з обробкою помилок."""
    try:
        from bot.handlers.today import send_evening_summary
        await send_evening_summary(user_id, bot)
        logger.info(f"🌙 Вечірній підсумок надіслано (user={user_id})")
    except Exception as e:
        logger.error(f"❌ Помилка вечірнього підсумку: {e}")


# ╔════════════════════════════════════════════════════════════════════════════╗
# ║                              SNOOZE                                          ║
# ╚════════════════════════════════════════════════════════════════════════════╝

async def schedule_snooze(user_id: int, bot, minutes: int, habit_id: int = None) -> None:
    """
    Відкласти нагадування на N хвилин.
    Створює одноразовий job.
    
    habit_id — якщо задано, надсилає нагадування конкретної звички.
    """
    sched = get_scheduler()
    
    settings = await queries.get_user_settings(user_id)
    tz_name = settings.get('timezone', 'Europe/Berlin') if settings else 'Europe/Berlin'
    
    try:
        from zoneinfo import ZoneInfo
    except ImportError:
        from backports.zoneinfo import ZoneInfo
    
    user_tz = ZoneInfo(tz_name)
    run_at = datetime.now(user_tz) + timedelta(minutes=minutes)
    
    job_id = f"snooze_{user_id}_{habit_id}" if habit_id else f"snooze_{user_id}"
    
    # Видаляємо попередній snooze якщо є
    try:
        sched.remove_job(job_id)
    except Exception:
        pass
    
    if habit_id:
        # Snooze конкретної звички
        sched.add_job(
            _run_habit_snooze,
            DateTrigger(run_date=run_at),
            id=job_id,
            args=[user_id, bot, habit_id],
            replace_existing=True,
            name=f"Snooze звичка #{habit_id} ({minutes} хв)"
        )
    else:
        # Snooze morning review
        sched.add_job(
            _run_morning_review,
            DateTrigger(run_date=run_at),
            id=job_id,
            args=[user_id, bot],
            replace_existing=True,
            name=f"Snooze ({minutes} хв)"
        )
    
    logger.info(f"⏰ Snooze: {minutes} хв → {run_at.strftime('%H:%M')}")


async def _run_habit_snooze(user_id: int, bot, habit_id: int) -> None:
    """Надіслати нагадування конкретної звички після snooze."""
    try:
        habit = await queries.get_goal_by_id(habit_id, user_id)
        if habit and habit.get('status') == 'active':
            await _send_habit_reminder(user_id, bot, habit)
            logger.info(f"⏰ Snooze нагадування звички #{habit_id} (user={user_id})")
    except Exception as e:
        logger.error(f"❌ Помилка snooze звички: {e}")
