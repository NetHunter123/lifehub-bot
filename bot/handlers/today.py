"""
Обробник /today — Dashboard на сьогодні.
LifeHub Bot v4.0

АРХІТЕКТУРА:
- time_blocks ВИДАЛЕНО!
- Замість них: recurring tasks з is_fixed=1
- Habits ОКРЕМО від recurring tasks (streak vs статистика)

Елементи dashboard:
1. Recurring tasks (is_fixed=1: школа, робота; is_fixed=0: гнучкі)
2. One-time tasks (з дедлайном сьогодні/прострочені)
3. Habits (зі streak tracking)

Два режими відображення:
- За часом (chronological) — default
- За типом (grouped)
"""

from datetime import date
from aiogram import Router, F
from aiogram.types import Message, CallbackQuery
from aiogram.filters import Command

from bot.database import queries
from bot.keyboards import today as kb
from bot.locales import get_locale


router = Router()


async def _get_lang(user_id: int) -> str:
    """Отримати мову користувача."""
    return await queries.get_user_language(user_id)


# ╔════════════════════════════════════════════════════════════════════════════╗
# ║                              КОМАНДИ                                         ║
# ╚════════════════════════════════════════════════════════════════════════════╝

@router.message(Command("today"))
async def cmd_today(message: Message, sort_mode: str = 'time', user_id: int = None):
    """Показати dashboard на сьогодні."""
    user_id = user_id or message.from_user.id
    lang = await _get_lang(user_id)
    locale = get_locale(lang)

    schedule = await queries.get_today_schedule(user_id)

    today = date.today()
    weekday = locale.TODAY['weekdays'][today.isoweekday() - 1]
    date_str = today.strftime("%d.%m")

    if not schedule['timeline']:
        text = f"{locale.TODAY['header'].format(weekday=weekday, date=date_str)}\n\n{locale.TODAY['empty']}"

        # Додаємо інфо про цілі навіть на порожньому dashboard
        goals_text = await _render_goals_tree(user_id)
        if goals_text:
            text += f"\n\n{locale.TODAY['goals_header']}\n{goals_text}"

        await message.answer(text, parse_mode="HTML", reply_markup=kb.get_today_keyboard())
        return

    if sort_mode == 'time':
        text = await _format_by_time(schedule, weekday, date_str, locale)
    else:
        text = await _format_by_type(schedule, weekday, date_str, locale)

    # Рахуємо прогрес
    done_count = 0
    total_count = len(schedule['timeline'])

    for item in schedule['timeline']:
        if item['type'] == 'habit':
            if item.get('today_status') in ('done', 'skipped'):
                done_count += 1
        elif item['type'] == 'task':
            if item.get('is_completed'):
                done_count += 1
        elif item['type'] == 'recurring_task':
            if item['occurrence']['status'] in ('done', 'skipped'):
                done_count += 1

    percent = int(done_count / total_count * 100) if total_count > 0 else 0
    text += f"\n{locale.TODAY['progress'].format(done=done_count, total=total_count, percent=percent)}"

    # Додаємо секцію активних цілей з ієрархією
    goals_text = await _render_goals_tree(user_id)
    if goals_text:
        text += f"\n\n{locale.TODAY['goals_header']}\n{goals_text}"

    await message.answer(
        text,
        parse_mode="HTML",
        reply_markup=kb.get_today_keyboard(sort_mode)
    )


async def _render_goals_tree(user_id: int) -> str:
    """
    Рендерить дерево цілей для dashboard.
    Повертає текст з ієрархією або пустий рядок якщо цілей немає.
    """
    all_goals = await queries.get_all_goals(user_id, status='active')
    goals = [g for g in all_goals if g['goal_type'] in ('project', 'target', 'metric')]

    if not goals:
        return ""

    type_emojis = {'project': '📁', 'target': '🎯', 'metric': '📊'}

    # Будуємо дерево
    goals_by_id = {g['id']: g for g in goals}
    root_goals = []
    children_map = {}

    for g in goals:
        pid = g.get('parent_id')
        if pid and pid in goals_by_id:
            children_map.setdefault(pid, []).append(g)
        else:
            root_goals.append(g)

    lines = []

    def _render(goal, depth=0):
        indent = "  " * depth + ("├ " if depth > 0 else "")
        emoji = type_emojis.get(goal['goal_type'], '📌')

        if goal['goal_type'] == 'target':
            current = goal.get('current_value', 0) or 0
            target_v = goal.get('target_value', 1) or 1
            unit = goal.get('unit', '')
            lines.append(f"{indent}{emoji} {goal['title']} — {current}/{target_v} {unit}")
        elif goal['goal_type'] == 'metric':
            min_v = goal.get('target_min') or '?'
            max_v = goal.get('target_max') or '?'
            lines.append(f"{indent}{emoji} {goal['title']} ({min_v}-{max_v})")
        else:
            progress = goal.get('progress', 0)
            lines.append(f"{indent}{emoji} {goal['title']} — {progress}%")

        for child in children_map.get(goal['id'], []):
            _render(child, depth + 1)

    for g in root_goals:
        _render(g)

    return "\n".join(lines)


async def _format_by_time(schedule: dict, weekday: str, date_str: str, locale) -> str:
    """Форматування по часу (chronological)."""
    text = f"{locale.TODAY['header'].format(weekday=weekday, date=date_str)}\n\n"

    # Елементи з часом
    with_time = [i for i in schedule['timeline'] if i.get('time')]
    without_time = [i for i in schedule['timeline'] if not i.get('time')]

    for item in with_time:
        line = _format_timeline_item(item)
        text += f"{line}\n"

    if without_time:
        text += f"\n{locale.TODAY['no_time']}\n"
        for item in without_time:
            line = _format_timeline_item(item)
            text += f"{line}\n"

    return text


async def _format_by_type(schedule: dict, weekday: str, date_str: str, locale) -> str:
    """Форматування по типу (grouped)."""
    text = f"{locale.TODAY['header'].format(weekday=weekday, date=date_str)}\n\n"

    # Групуємо
    fixed = [i for i in schedule['timeline'] if i['type'] == 'recurring_task' and i.get('is_fixed')]
    recurring = [i for i in schedule['timeline'] if i['type'] == 'recurring_task' and not i.get('is_fixed')]
    tasks = [i for i in schedule['timeline'] if i['type'] == 'task']
    habits = [i for i in schedule['timeline'] if i['type'] == 'habit']

    if fixed:
        text += f"{locale.TODAY['group_fixed']}\n"
        for item in fixed:
            line = _format_timeline_item(item, show_type=False)
            text += f"  {line}\n"
        text += "\n"

    if tasks:
        text += f"{locale.TODAY['group_tasks']}\n"
        for item in sorted(tasks, key=lambda x: x.get('priority', 2)):
            line = _format_timeline_item(item, show_type=False)
            text += f"  {line}\n"
        text += "\n"

    if recurring:
        text += f"{locale.TODAY['group_recurring']}\n"
        for item in recurring:
            line = _format_timeline_item(item, show_type=False)
            text += f"  {line}\n"
        text += "\n"

    if habits:
        text += f"{locale.TODAY['group_habits']}\n"
        for item in habits:
            line = _format_timeline_item(item, show_type=False)
            text += f"  {line}\n"

    return text


def _format_timeline_item(item: dict, show_type: bool = True) -> str:
    """Форматування одного елемента timeline."""
    item_type = item['type']

    # Визначаємо статус
    if item_type == 'habit':
        if item.get('today_status') == 'done':
            status = "✅"
        elif item.get('today_status') == 'skipped':
            status = "⏭"
        else:
            status = "⬜"
    elif item_type == 'task':
        status = "✅" if item.get('is_completed') else "⬜"
    elif item_type == 'recurring_task':
        occ_status = item['occurrence']['status']
        if occ_status == 'done':
            status = "✅"
        elif occ_status == 'skipped':
            status = "⏭"
        else:
            status = "⬜"
    else:
        status = "•"

    # Час
    time_str = ""
    if item.get('time'):
        time_str = f"{item['time']} "
        if item.get('end_time'):
            time_str = f"{item['time']}-{item['end_time']} "

    # Пріоритет для tasks
    priority_str = ""
    if item_type == 'task':
        priority_map = {
            0: "🔴", 1: "🟠", 2: "🟡", 3: "🟢",
            'urgent': "🔴", 'high': "🟠", 'medium': "🟡", 'low': "🟢"
        }
        p = item.get('priority', 2)
        priority_str = f"{priority_map.get(p, '🟡')} "

    # Фіксований час
    fixed_str = ""
    if item.get('is_fixed'):
        fixed_str = " 📌"

    # Streak для habits
    streak_str = ""
    if item_type == 'habit' and item.get('streak', 0) > 0:
        streak_str = f" 🔥{item['streak']}"

    # Occurrence number для recurring
    occ_str = ""
    if item_type == 'recurring_task':
        occ_num = item['occurrence'].get('occurrence_number', 0)
        if occ_num > 0:
            occ_str = f" [#{occ_num}]"

    # Прив'язка до проєкту
    goal_str = ""
    if item.get('goal_title'):
        goal_str = f" → {item['goal_title']}"
    elif item.get('parent_id'):
        goal_str = " → 📁"

    return f"{status} {time_str}{priority_str}{item['title']}{streak_str}{occ_str}{fixed_str}{goal_str}"


# ╔════════════════════════════════════════════════════════════════════════════╗
# ║                            CALLBACK ACTIONS                                  ║
# ╚════════════════════════════════════════════════════════════════════════════╝

@router.callback_query(F.data == "today:refresh")
async def callback_today_refresh(callback: CallbackQuery):
    """Оновити dashboard."""
    user_id = callback.from_user.id
    lang = await _get_lang(user_id)
    locale = get_locale(lang)
    await cmd_today(callback.message, user_id=user_id)
    await callback.answer(locale.TODAY['refreshed'])


@router.callback_query(F.data.startswith("today:sort:"))
async def callback_today_sort(callback: CallbackQuery):
    """Змінити режим сортування."""
    sort_mode = callback.data.replace("today:sort:", "")
    await cmd_today(callback.message, sort_mode=sort_mode, user_id=callback.from_user.id)
    await callback.answer()


# ╔════════════════════════════════════════════════════════════════════════════╗
# ║                         RECURRING TASK ACTIONS                               ║
# ╚════════════════════════════════════════════════════════════════════════════╝

@router.callback_query(F.data.startswith("recurring:done:"))
async def callback_recurring_done(callback: CallbackQuery):
    """Позначити recurring task виконаним."""
    task_id = int(callback.data.split(":")[-1])
    user_id = callback.from_user.id
    lang = await _get_lang(user_id)
    locale = get_locale(lang)

    # Переконуємось що occurrence існує
    await queries.get_or_create_occurrence(task_id, user_id)
    success = await queries.complete_occurrence(task_id, user_id)

    if success:
        task = await queries.get_task_by_id(task_id, user_id)
        occ = await queries.get_or_create_occurrence(task_id, user_id)

        await callback.answer(
            locale.RECURRING['marked_done'].format(
                title=task['title'] if task else '',
                occurrence_number=occ.get('occurrence_number', 0)
            ),
            show_alert=True
        )
        await cmd_today(callback.message, user_id=user_id)
    else:
        await callback.answer(locale.TODAY['error'], show_alert=True)


@router.callback_query(F.data.startswith("recurring:skip:"))
async def callback_recurring_skip(callback: CallbackQuery):
    """Пропустити recurring task."""
    task_id = int(callback.data.split(":")[-1])
    user_id = callback.from_user.id
    lang = await _get_lang(user_id)
    locale = get_locale(lang)

    await queries.get_or_create_occurrence(task_id, user_id)
    success = await queries.skip_occurrence(task_id, user_id)

    if success:
        task = await queries.get_task_by_id(task_id, user_id)
        await callback.answer(
            locale.RECURRING['marked_skip'].format(title=task['title'] if task else ''),
            show_alert=True
        )
        await cmd_today(callback.message, user_id=user_id)
    else:
        await callback.answer(locale.TODAY['error'], show_alert=True)


@router.callback_query(F.data.startswith("recurring:undone:"))
async def callback_recurring_undone(callback: CallbackQuery):
    """Скасувати виконання recurring task."""
    task_id = int(callback.data.split(":")[-1])
    user_id = callback.from_user.id
    lang = await _get_lang(user_id)
    locale = get_locale(lang)

    await queries.uncomplete_occurrence(task_id, user_id)

    await callback.answer(locale.TODAY['undone'])
    await cmd_today(callback.message, user_id=user_id)


@router.callback_query(F.data.startswith("recurring:unskip:"))
async def callback_recurring_unskip(callback: CallbackQuery):
    """Повернути пропущений recurring task."""
    task_id = int(callback.data.split(":")[-1])
    user_id = callback.from_user.id
    lang = await _get_lang(user_id)
    locale = get_locale(lang)

    success = await queries.unskip_occurrence(task_id, user_id)

    if success:
        await callback.answer(locale.TODAY['returned'])
        await cmd_today(callback.message, user_id=user_id)
    else:
        await callback.answer(locale.TODAY['error'], show_alert=True)


@router.callback_query(F.data.startswith("recurring:stats:"))
async def callback_recurring_stats(callback: CallbackQuery):
    """Показати статистику recurring task."""
    task_id = int(callback.data.split(":")[-1])
    user_id = callback.from_user.id
    lang = await _get_lang(user_id)
    locale = get_locale(lang)

    task = await queries.get_task_by_id(task_id, user_id)
    stats = await queries.get_task_occurrence_stats(task_id)

    if not task:
        await callback.answer(locale.TODAY['not_found'], show_alert=True)
        return

    text = (
        f"\n{locale.TODAY['stats_title'].format(title=task['title'])}\n\n"
        f"{locale.TODAY['stats_header']}\n"
        f"{locale.TODAY['stats_total'].format(total=stats['total'])}\n"
        f"{locale.TODAY['stats_done'].format(done=stats['done'])}\n"
        f"{locale.TODAY['stats_skipped'].format(skipped=stats['skipped'])}\n"
        f"{locale.TODAY['stats_rate'].format(rate=stats['success_rate'])}\n"
    )

    await callback.message.edit_text(text, parse_mode="HTML")
    await callback.answer()


# ╔════════════════════════════════════════════════════════════════════════════╗
# ║                         MORNING/EVENING REMINDERS                            ║
# ╚════════════════════════════════════════════════════════════════════════════╝

@router.message(Command("morning"))
async def cmd_morning(message: Message):
    """Примусово показати ранковий огляд."""
    await send_morning_review(message.from_user.id, message.bot)


@router.message(Command("evening"))
async def cmd_evening(message: Message):
    """Примусово показати вечірній підсумок."""
    await send_evening_summary(message.from_user.id, message.bot)


async def send_morning_review(user_id: int, bot) -> None:
    """
    Ранковий огляд (08:00).
    Викликається з APScheduler.
    """
    lang = await _get_lang(user_id)
    locale = get_locale(lang)

    schedule = await queries.get_today_schedule(user_id)

    today = date.today()
    weekday = locale.TODAY['weekdays'][today.isoweekday() - 1]

    text = locale.TODAY['morning_greeting'].format(weekday=weekday)

    # Задачі
    tasks = schedule['one_time_tasks']
    if tasks:
        text += f"{locale.TODAY['morning_tasks'].format(count=len(tasks))}\n"
        priority_icons = {
            0: "🔴", 1: "🟠", 2: "🟡", 3: "🟢",
            'urgent': "🔴", 'high': "🟠", 'medium': "🟡", 'low': "🟢"
        }
        for t in tasks[:5]:
            p_icon = priority_icons.get(t.get('priority', 2), '🟡')
            time_str = f" — {t['scheduled_time']}" if t.get('scheduled_time') else ""
            text += f"  {p_icon} [{t['id']}] {t['title']}{time_str}\n"
        if len(tasks) > 5:
            text += f"{locale.TODAY['and_more'].format(count=len(tasks) - 5)}\n"
        text += "\n"

    # Recurring
    recurring = schedule['recurring_tasks']
    if recurring:
        text += f"{locale.TODAY['morning_recurring'].format(count=len(recurring))}\n"
        for r in recurring[:3]:
            time_str = f"{r['scheduled_time']} " if r.get('scheduled_time') else ""
            fixed = "📌" if r.get('is_fixed') else ""
            text += f"  • {time_str}{r['title']} {fixed}\n"
        text += "\n"

    # Звички
    habits = schedule['habits']
    if habits:
        text += f"{locale.TODAY['morning_habits'].format(count=len(habits))}\n"
        for h in habits:
            streak = f"🔥{h.get('current_streak', 0)}" if h.get('current_streak', 0) > 0 else ""
            text += f"  ⬜ {h['title']} {streak}\n"
        text += "\n"

    text += locale.TODAY['good_day']

    await bot.send_message(
        user_id,
        text,
        parse_mode="HTML",
        reply_markup=kb.get_morning_keyboard()
    )


async def send_evening_summary(user_id: int, bot) -> None:
    """
    Вечірній підсумок (21:00).
    Викликається з APScheduler.
    """
    lang = await _get_lang(user_id)
    locale = get_locale(lang)

    schedule = await queries.get_today_schedule(user_id)

    text = locale.TODAY['evening_header']

    # Задачі
    tasks = schedule['one_time_tasks']
    if tasks:
        done = sum(1 for t in tasks if t['is_completed'])
        text += f"{locale.TODAY['evening_tasks'].format(done=done, total=len(tasks))}\n"
        for t in tasks:
            status = "✅" if t['is_completed'] else "❌"
            text += f"  {status} {t['title']}\n"
        text += "\n"

    # Звички
    habits = schedule['habits']
    if habits:
        done = sum(1 for h in habits if h.get('today_status') in ('done', 'skipped'))
        text += f"{locale.TODAY['evening_habits'].format(done=done, total=len(habits))}\n"
        for h in habits:
            if h.get('today_status') == 'done':
                status = "✅"
                streak_info = locale.TODAY['evening_streak'].format(
                    streak=h.get('current_streak', 0)
                )
            elif h.get('today_status') == 'skipped':
                status = "⏭"
                streak_info = ""
            else:
                status = "❌"
                streak_info = locale.TODAY['evening_streak_lost']
            text += f"  {status} {h['title']}{streak_info}\n"

    await bot.send_message(
        user_id,
        text,
        parse_mode="HTML",
        reply_markup=kb.get_evening_keyboard()
    )


@router.callback_query(F.data == "today:start_day")
async def callback_start_day(callback: CallbackQuery):
    """Кнопка 'Почати день'."""
    user_id = callback.from_user.id
    lang = await _get_lang(user_id)
    locale = get_locale(lang)
    await callback.message.edit_text(locale.TODAY['start_day'])
    await callback.answer()


@router.callback_query(F.data.startswith("today:snooze:"))
async def callback_snooze(callback: CallbackQuery):
    """Відкласти нагадування через APScheduler."""
    minutes = int(callback.data.split(":")[-1])
    user_id = callback.from_user.id
    lang = await _get_lang(user_id)
    locale = get_locale(lang)

    try:
        from bot.services.scheduler import schedule_snooze
        await schedule_snooze(user_id, callback.bot, minutes)
        await callback.message.edit_text(locale.TODAY['snooze'].format(minutes=minutes))
    except ImportError:
        await callback.message.edit_text(
            locale.TODAY['snooze_no_scheduler'].format(minutes=minutes),
            parse_mode="HTML"
        )

    await callback.answer()


@router.callback_query(F.data == "today:note")
async def callback_today_note(callback: CallbackQuery):
    """Додати нотатку до дня."""
    user_id = callback.from_user.id
    lang = await _get_lang(user_id)
    locale = get_locale(lang)
    await callback.answer(locale.TODAY['in_development'], show_alert=True)


@router.callback_query(F.data.startswith("reminder:snooze:"))
async def callback_reminder_snooze(callback: CallbackQuery):
    """
    Відкласти нагадування звички.
    Callback: reminder:snooze:{habit_id}:{minutes}
    """
    parts = callback.data.split(":")
    habit_id = int(parts[2])
    minutes = int(parts[3])
    user_id = callback.from_user.id
    lang = await _get_lang(user_id)
    locale = get_locale(lang)

    try:
        from bot.services.scheduler import schedule_snooze
        await schedule_snooze(user_id, callback.bot, minutes, habit_id=habit_id)
        await callback.message.edit_text(locale.TODAY['snooze'].format(minutes=minutes))
    except Exception as e:
        await callback.message.edit_text(
            locale.TODAY['snooze_error'].format(error=str(e)[:100])
        )

    await callback.answer()


@router.callback_query(F.data == "today:plan_tomorrow")
async def callback_plan_tomorrow(callback: CallbackQuery):
    """Планувати завтра."""
    user_id = callback.from_user.id
    lang = await _get_lang(user_id)
    locale = get_locale(lang)
    await callback.answer(locale.TODAY['plan_tomorrow'], show_alert=True)
