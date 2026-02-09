"""
Обробники звичок.
LifeHub Bot v4.0

ВАЖЛИВО: Habits ≠ Recurring Tasks!
- Habit: streak tracking, мотивація безперервністю
- Recurring Task: статистика виконання, БЕЗ streak

Streak правила:
- 'done' або 'skipped' — streak зберігається
- Пропуск без логу — streak = 0
"""

import re
from datetime import date, datetime

import aiosqlite
from aiogram import Router, F
from aiogram.types import Message, CallbackQuery
from aiogram.filters import Command
from aiogram.fsm.context import FSMContext

# Старий код (створення, перегляд, видалення)
from bot.database import queries
from bot.states.states import HabitCreation, HabitEdit
from bot.keyboards import habits as kb
from bot.keyboards.reply import get_main_menu, get_cancel_keyboard
from bot.locales import uk, get_locale

# Новий код (edit handlers) — db-варіанти та аліаси
from bot.config import DATABASE_PATH
from bot.database.queries import (
    get_goal_by_id,
    get_goals_by_type_db as get_goals_by_type_direct,
    update_goal,
    get_habit_stats,
    get_habit_by_id,
    update_habit,
    is_habit_done_today,
)
from bot.keyboards.habits import (
    get_habit_edit_keyboard,
    get_frequency_edit_keyboard,
    get_days_select_keyboard,
    get_habit_time_edit_keyboard,
    get_duration_edit_keyboard,
    get_parent_select_keyboard,
    get_habit_view_keyboard,
)

router = Router()


# Регулярний вираз для валідації часу
TIME_PATTERN = re.compile(r'^(\d{1,2}):(\d{2})$')


# ╔════════════════════════════════════════════════════════════════════════════╗
# ║                              КОМАНДИ                                         ║
# ╚════════════════════════════════════════════════════════════════════════════╝

@router.message(Command("habits"))
async def cmd_habits(message: Message):
    """Показати звички на сьогодні."""
    user_id = message.from_user.id
    habits = await queries.get_habits_today(user_id)
    
    if not habits:
        from aiogram.utils.keyboard import InlineKeyboardBuilder
        builder = InlineKeyboardBuilder()
        builder.button(text="➕ Додати звичку", callback_data="habit:add")
        await message.answer(
            f"{uk.HABITS['title_today']}\n\n{uk.HABITS['empty']}",
            parse_mode="HTML",
            reply_markup=builder.as_markup()
        )
        return
    
    today = date.today()
    weekday = uk.TODAY['weekdays'][today.isoweekday() - 1]
    
    text = f"{uk.HABITS['title_today']} ({weekday})\n\n"
    
    done_count = 0
    
    for habit in habits:
        # Визначаємо статус
        today_status = habit.get('today_status')
        if today_status == 'done':
            status = "✅"
            done_count += 1
        elif today_status == 'skipped':
            status = "⏭"
            done_count += 1  # skipped теж рахується як "зроблено"
        else:
            status = "⬜"
        
        streak = habit.get('current_streak', 0)
        streak_text = f" 🔥{streak}" if streak > 0 else ""
        
        time_text = ""
        if habit.get('reminder_time'):
            time_text = f" {habit['reminder_time']}"
        
        text += f"{status}{time_text} {habit['title']}{streak_text}\n"
    
    text += f"\n📊 Прогрес: {done_count}/{len(habits)}"
    
    await message.answer(
        text,
        parse_mode="HTML",
        reply_markup=kb.get_habits_today(habits)
    )


@router.message(Command("habit_add"))
async def cmd_habit_add(message: Message, state: FSMContext):
    """Почати створення звички."""
    await state.clear()
    await state.set_state(HabitCreation.title)
    
    await message.answer(
        uk.HABITS['create_title'],
        parse_mode="HTML",
        reply_markup=get_cancel_keyboard()
    )


# ╔════════════════════════════════════════════════════════════════════════════╗
# ║                         ДІАЛОГ СТВОРЕННЯ                                     ║
# ╚════════════════════════════════════════════════════════════════════════════╝

@router.message(HabitCreation.title)
async def habit_title(message: Message, state: FSMContext):
    """Отримуємо назву звички."""
    if message.text == "❌ Скасувати":
        await state.clear()
        await message.answer(uk.CANCELLED, reply_markup=get_main_menu())
        return
    
    await state.update_data(title=message.text)
    await state.set_state(HabitCreation.frequency)
    
    await message.answer(
        uk.HABITS['create_frequency'],
        reply_markup=kb.get_frequency_keyboard()
    )


@router.callback_query(HabitCreation.frequency, F.data.startswith("habit:freq:"))
async def habit_frequency(callback: CallbackQuery, state: FSMContext):
    """Отримуємо частоту."""
    frequency = callback.data.replace("habit:freq:", "")
    
    if frequency == "custom":
        await state.update_data(frequency="custom", selected_days=[])
        await state.set_state(HabitCreation.schedule_days)
        await callback.message.edit_text(
            uk.HABITS['create_days'],
            reply_markup=kb.get_weekdays_keyboard([])
        )
    else:
        await state.update_data(frequency=frequency)
        await state.set_state(HabitCreation.reminder_time)
        await callback.message.edit_text(
            uk.HABITS['create_time'],
            reply_markup=kb.get_time_keyboard()
        )
    
    await callback.answer()


@router.callback_query(HabitCreation.schedule_days, F.data.startswith("habit:day:"))
async def habit_day_toggle(callback: CallbackQuery, state: FSMContext):
    """Перемикання дня тижня."""
    day = int(callback.data.replace("habit:day:", ""))
    data = await state.get_data()
    selected = data.get('selected_days', [])
    
    if day in selected:
        selected.remove(day)
    else:
        selected.append(day)
    
    await state.update_data(selected_days=selected)
    await callback.message.edit_reply_markup(
        reply_markup=kb.get_weekdays_keyboard(selected)
    )
    await callback.answer()


@router.callback_query(HabitCreation.schedule_days, F.data == "habit:days:done")
async def habit_days_done(callback: CallbackQuery, state: FSMContext):
    """Завершення вибору днів."""
    data = await state.get_data()
    selected = data.get('selected_days', [])
    
    if not selected:
        await callback.answer("⚠️ Обери хоча б один день", show_alert=True)
        return
    
    schedule_days = ",".join(str(d) for d in sorted(selected))
    await state.update_data(schedule_days=schedule_days)
    
    await state.set_state(HabitCreation.reminder_time)
    await callback.message.edit_text(
        uk.HABITS['create_time'],
        reply_markup=kb.get_time_keyboard()
    )
    await callback.answer()


@router.callback_query(HabitCreation.reminder_time, F.data.startswith("habit:time:"))
async def habit_time(callback: CallbackQuery, state: FSMContext):
    """Отримуємо час нагадування."""
    time_value = callback.data.replace("habit:time:", "")
    
    if time_value == "custom":
        await state.set_state(HabitCreation.time_custom)
        await callback.message.edit_text("⏰ Введи час (ГГ:ХХ):")
        await callback.answer()
        return
    
    reminder_time = None if time_value == "none" else time_value
    await state.update_data(reminder_time=reminder_time)
    
    await state.set_state(HabitCreation.duration)
    await callback.message.edit_text(
        uk.HABITS['create_duration'],
        reply_markup=kb.get_duration_keyboard()
    )
    await callback.answer()


@router.message(HabitCreation.time_custom)
async def habit_time_custom(message: Message, state: FSMContext):
    """Отримуємо кастомний час."""
    text = message.text.strip()
    
    try:
        if ":" not in text:
            raise ValueError
        hours, minutes = text.split(":")
        if not (0 <= int(hours) <= 23 and 0 <= int(minutes) <= 59):
            raise ValueError
        reminder_time = f"{int(hours):02d}:{int(minutes):02d}"
    except ValueError:
        await message.answer(uk.ERRORS['invalid_time'])
        return
    
    await state.update_data(reminder_time=reminder_time)
    await state.set_state(HabitCreation.duration)
    
    await message.answer(
        uk.HABITS['create_duration'],
        reply_markup=kb.get_duration_keyboard()
    )


@router.callback_query(HabitCreation.duration, F.data.startswith("habit:duration:"))
async def habit_duration(callback: CallbackQuery, state: FSMContext):
    """Отримуємо тривалість."""
    duration_value = callback.data.replace("habit:duration:", "")
    
    duration = None if duration_value == "none" else int(duration_value)
    await state.update_data(duration_minutes=duration)
    
    # Перевіряємо чи є проєкти
    user_id = callback.from_user.id
    projects = await queries.get_projects(user_id)
    
    if projects:
        await state.set_state(HabitCreation.parent)
        from bot.keyboards.goals import get_parent_keyboard
        await callback.message.edit_text(
            uk.HABITS['create_parent'],
            reply_markup=get_parent_keyboard(projects)
        )
    else:
        await _create_habit(callback, state)
    
    await callback.answer()


@router.callback_query(HabitCreation.parent, F.data.startswith("goal:parent:"))
async def habit_parent(callback: CallbackQuery, state: FSMContext):
    """Отримуємо батьківський проєкт."""
    parent_value = callback.data.replace("goal:parent:", "")
    
    parent_id = None if parent_value == "none" else int(parent_value)
    await state.update_data(parent_id=parent_id)
    
    await _create_habit(callback, state)


async def _create_habit(callback: CallbackQuery, state: FSMContext):
    """Фінальне створення звички."""
    data = await state.get_data()
    user_id = callback.from_user.id
    
    habit_id = await queries.create_goal(
        user_id=user_id,
        title=data['title'],
        goal_type='habit',
        frequency=data.get('frequency', 'daily'),
        schedule_days=data.get('schedule_days'),
        reminder_time=data.get('reminder_time'),
        duration_minutes=data.get('duration_minutes'),
        parent_id=data.get('parent_id'),
    )
    
    await state.clear()
    
    freq_labels = {
        'daily': 'Щодня',
        'weekdays': 'По буднях',
        'custom': 'Обрані дні'
    }
    
    parent_str = "Без проєкту"
    if data.get('parent_id'):
        parent = await queries.get_goal_by_id(data['parent_id'], user_id)
        if parent:
            parent_str = parent['title']
    
    text = uk.HABITS['create_confirm'].format(
        title=data['title'],
        frequency=freq_labels.get(data.get('frequency', 'daily'), data.get('frequency')),
        time=data.get('reminder_time') or 'Без часу',
        duration=data.get('duration_minutes') or '—',
        parent=parent_str
    )
    
    await callback.message.edit_text(text, parse_mode="HTML")
    await callback.answer("✅ Звичку створено!")


# ╔════════════════════════════════════════════════════════════════════════════╗
# ║                            CALLBACK ACTIONS                                  ║
# ╚════════════════════════════════════════════════════════════════════════════╝

@router.callback_query(F.data == "habit:add")
async def callback_habit_add(callback: CallbackQuery, state: FSMContext):
    """Додати звичку через inline."""
    await state.clear()
    await state.set_state(HabitCreation.title)
    
    await callback.message.answer(
        uk.HABITS['create_title'],
        parse_mode="HTML",
        reply_markup=get_cancel_keyboard()
    )
    await callback.answer()


@router.callback_query(F.data == "habits:today")
async def callback_habits_today(callback: CallbackQuery):
    """Повернутись до списку звичок."""
    await cmd_habits(callback.message)
    await callback.answer()


@router.callback_query(F.data.startswith("habit:view:"))
async def callback_habit_view(callback: CallbackQuery):
    """Переглянути деталі звички."""
    habit_id = int(callback.data.split(":")[-1])
    user_id = callback.from_user.id
    
    habit = await queries.get_goal_by_id(habit_id, user_id)
    
    if not habit or habit['goal_type'] != 'habit':
        await callback.answer("❌ Звичку не знайдено", show_alert=True)
        return
    
    freq_labels = {
        'daily': 'Щодня',
        'weekdays': 'По буднях (Пн-Пт)',
        'custom': 'Обрані дні'
    }
    
    text = f"""
✅ <b>{habit['title']}</b>

🔥 Поточна серія: <b>{habit.get('current_streak', 0)}</b> днів
🏆 Найдовша: <b>{habit.get('longest_streak', 0)}</b> днів

📅 Частота: {freq_labels.get(habit.get('frequency'), habit.get('frequency'))}
⏰ Час: {habit.get('reminder_time') or 'Не вказано'}
⏱ Тривалість: {habit.get('duration_minutes') or '—'} хв
"""
    
    await callback.message.edit_text(
        text,
        parse_mode="HTML",
        reply_markup=kb.get_habit_actions(habit_id)
    )
    await callback.answer()


@router.callback_query(F.data.startswith("habit:done:"))
async def callback_habit_done(callback: CallbackQuery):
    """Позначити звичку виконаною."""
    habit_id = int(callback.data.split(":")[-1])
    user_id = callback.from_user.id
    
    await queries.log_habit(habit_id, user_id, 'done')
    
    habit = await queries.get_goal_by_id(habit_id, user_id)
    streak = habit.get('current_streak', 0) if habit else 0
    title = habit['title'] if habit else ''
    
    await callback.answer(
        uk.HABITS['marked_done'].format(title=title, streak=streak),
        show_alert=True
    )
    
    await cmd_habits(callback.message)


@router.callback_query(F.data.startswith("habit:skip:"))
async def callback_habit_skip(callback: CallbackQuery):
    """Пропустити звичку (streak зберігається)."""
    habit_id = int(callback.data.split(":")[-1])
    user_id = callback.from_user.id
    
    await queries.log_habit(habit_id, user_id, 'skipped')
    
    habit = await queries.get_goal_by_id(habit_id, user_id)
    title = habit['title'] if habit else ''
    
    await callback.answer(
        uk.HABITS['marked_skip'].format(title=title),
        show_alert=True
    )
    
    await cmd_habits(callback.message)


@router.callback_query(F.data.startswith("habit:undone:"))
async def callback_habit_undone(callback: CallbackQuery):
    """Скасувати виконання звички."""
    habit_id = int(callback.data.split(":")[-1])
    user_id = callback.from_user.id
    
    # Видаляємо лог за сьогодні
    db = await queries.get_db()
    try:
        today = date.today().isoformat()
        await db.execute(
            "DELETE FROM habit_logs WHERE goal_id = ? AND user_id = ? AND date = ?",
            (habit_id, user_id, today)
        )
        await db.commit()
    finally:
        await db.close()
    
    await callback.answer("↩️ Скасовано")
    await cmd_habits(callback.message)


@router.callback_query(F.data == "habit:all_done")
async def callback_habit_all_done(callback: CallbackQuery):
    """Позначити всі звички виконаними."""
    user_id = callback.from_user.id
    habits = await queries.get_habits_today(user_id)
    
    count = 0
    for habit in habits:
        if habit.get('today_status') not in ('done', 'skipped'):
            await queries.log_habit(habit['id'], user_id, 'done')
            count += 1
    
    await callback.answer(f"✅ Позначено {count} звичок")
    await cmd_habits(callback.message)


@router.callback_query(F.data.startswith("habit:stats:"))
async def callback_habit_stats(callback: CallbackQuery):
    """Показати статистику звички."""
    habit_id = int(callback.data.split(":")[-1])
    user_id = callback.from_user.id
    
    habit = await queries.get_goal_by_id(habit_id, user_id)
    stats = await queries.get_habit_stats(habit_id, user_id)
    
    if not habit:
        await callback.answer("❌ Звичку не знайдено", show_alert=True)
        return
    
    text = uk.HABITS['stats_template'].format(
        title=habit['title'],
        current_streak=habit.get('current_streak', 0),
        longest_streak=habit.get('longest_streak', 0),
        month_done=stats.get('month_done', 0),
        month_total=stats.get('month_total', 0),
        month_rate=stats.get('month_rate', 0),
        total_done=stats.get('total_done', 0)
    )
    
    await callback.message.edit_text(
        text,
        parse_mode="HTML",
        reply_markup=kb.get_stats_keyboard(habit_id)
    )
    await callback.answer()


@router.callback_query(F.data.startswith("habit:delete:"))
async def callback_habit_delete(callback: CallbackQuery):
    """Підтвердження видалення."""
    habit_id = int(callback.data.split(":")[-1])
    
    await callback.message.edit_text(
        "🗑 <b>Видалити звичку?</b>\n\nСерія буде втрачена назавжди!",
        parse_mode="HTML",
        reply_markup=kb.get_delete_confirm(habit_id)
    )
    await callback.answer()


@router.callback_query(F.data.startswith("habit:delete_confirm:"))
async def callback_habit_delete_confirm(callback: CallbackQuery):
    """Фінальне видалення."""
    habit_id = int(callback.data.split(":")[-1])
    user_id = callback.from_user.id
    
    success = await queries.delete_goal(habit_id, user_id)
    
    if success:
        await callback.message.edit_text(uk.HABITS['deleted'])
        await callback.answer("🗑 Видалено")
    else:
        await callback.answer("❌ Помилка", show_alert=True)


@router.callback_query(F.data == "habit:cancel")
async def callback_habit_cancel(callback: CallbackQuery, state: FSMContext):
    """Скасування створення."""
    await state.clear()
    await callback.message.edit_text(uk.CANCELLED)
    await callback.answer()


# ═══════════════════════════════════════════════════════════════════════════════
#                         EDIT HANDLERS FOR HABITS
# ═══════════════════════════════════════════════════════════════════════════════

@router.callback_query(F.data.startswith("habit:edit:"))
async def callback_habit_edit(callback: CallbackQuery, state: FSMContext) -> None:
    """
    Відкрити меню редагування звички.
    Callback: habit:edit:{habit_id}
    """
    await state.clear()

    habit_id = int(callback.data.split(":")[2])

    async with aiosqlite.connect(DATABASE_PATH) as db:
        habit = await get_habit_by_id(db, habit_id)

    if not habit:
        await callback.answer("❌ Звичку не знайдено", show_alert=True)
        return

    await state.update_data(edit_habit_id=habit_id)

    locale = get_locale('uk')

    text = locale.HABITS['edit_title'].format(title=habit['title'])
    text += locale.HABITS['edit_select_field']

    keyboard = get_habit_edit_keyboard(habit_id)

    await callback.message.edit_text(text, reply_markup=keyboard, parse_mode="HTML")
    await callback.answer()


@router.callback_query(F.data.startswith("habit:edit_field:"))
async def callback_habit_edit_field(callback: CallbackQuery, state: FSMContext) -> None:
    """
    Обробка вибору поля для редагування.
    Callback: habit:edit_field:{habit_id}:{field}
    """
    parts = callback.data.split(":")
    habit_id = int(parts[2])
    field = parts[3]

    locale = get_locale('uk')

    await state.update_data(edit_habit_id=habit_id, edit_field=field)

    if field == "title":
        await state.set_state(HabitEdit.new_title)
        await callback.message.edit_text(locale.HABITS['edit_new_title'], parse_mode="HTML")

    elif field == "frequency":
        keyboard = get_frequency_edit_keyboard(habit_id)
        await callback.message.edit_text(
            locale.HABITS['edit_select_frequency'],
            reply_markup=keyboard,
            parse_mode="HTML"
        )

    elif field == "time":
        keyboard = get_habit_time_edit_keyboard(habit_id)
        await callback.message.edit_text(
            locale.HABITS['edit_new_time'],
            reply_markup=keyboard,
            parse_mode="HTML"
        )

    elif field == "duration":
        keyboard = get_duration_edit_keyboard(habit_id)
        await callback.message.edit_text(
            locale.HABITS['edit_new_duration'],
            reply_markup=keyboard,
            parse_mode="HTML"
        )

    elif field == "parent":
        user_id = callback.from_user.id
        async with aiosqlite.connect(DATABASE_PATH) as db:
            projects = await get_goals_by_type_direct(db, user_id, 'project')

        projects_list = [{'id': p['id'], 'title': p['title']} for p in projects]
        keyboard = get_parent_select_keyboard(habit_id, projects_list)

        await callback.message.edit_text(
            "📁 Оберіть проєкт:",
            reply_markup=keyboard,
            parse_mode="HTML"
        )

    await callback.answer()


@router.callback_query(F.data.startswith("habit:set_frequency:"))
async def callback_habit_set_frequency(callback: CallbackQuery, state: FSMContext) -> None:
    """
    Встановити нову частоту.
    Callback: habit:set_frequency:{habit_id}:{frequency}
    """
    parts = callback.data.split(":")
    habit_id = int(parts[2])
    frequency = parts[3]

    locale = get_locale('uk')

    if frequency == "custom":
        # Показуємо вибір днів
        async with aiosqlite.connect(DATABASE_PATH) as db:
            habit = await get_habit_by_id(db, habit_id)

        # Парсимо поточні дні
        schedule_days = habit.get('schedule_days', '')
        current_days = [int(d) for d in schedule_days.split(',') if d.strip().isdigit()]

        await state.update_data(edit_habit_id=habit_id, selected_days=current_days)

        keyboard = get_days_select_keyboard(habit_id, current_days)
        await callback.message.edit_text(
            locale.HABITS['edit_select_days'],
            reply_markup=keyboard,
            parse_mode="HTML"
        )
        await callback.answer()
        return

    # Маппінг частоти на schedule_days
    if frequency == "daily":
        schedule_days = None  # NULL означає щодня
    elif frequency == "weekdays":
        schedule_days = "0,1,2,3,4"  # Пн-Пт
    elif frequency == "weekends":
        schedule_days = "5,6"  # Сб-Нд
    else:
        schedule_days = None

    async with aiosqlite.connect(DATABASE_PATH) as db:
        await update_habit(db, habit_id, schedule_days=schedule_days)
        habit = await get_habit_by_id(db, habit_id)

    await callback.answer(locale.HABITS['edit_saved'], show_alert=False)
    await _show_habit_view(callback.message, habit, locale)
    await state.clear()


@router.callback_query(F.data.startswith("habit:toggle_day:"))
async def callback_habit_toggle_day(callback: CallbackQuery, state: FSMContext) -> None:
    """
    Перемкнути день тижня.
    Callback: habit:toggle_day:{habit_id}:{day_num}
    """
    parts = callback.data.split(":")
    habit_id = int(parts[2])
    day_num = int(parts[3])

    data = await state.get_data()
    selected_days = data.get('selected_days', [])

    if day_num in selected_days:
        selected_days.remove(day_num)
    else:
        selected_days.append(day_num)
        selected_days.sort()

    await state.update_data(selected_days=selected_days)

    keyboard = get_days_select_keyboard(habit_id, selected_days)
    await callback.message.edit_reply_markup(reply_markup=keyboard)
    await callback.answer()


@router.callback_query(F.data.startswith("habit:save_days:"))
async def callback_habit_save_days(callback: CallbackQuery, state: FSMContext) -> None:
    """
    Зберегти обрані дні.
    Callback: habit:save_days:{habit_id}
    """
    habit_id = int(callback.data.split(":")[2])

    data = await state.get_data()
    selected_days = data.get('selected_days', [])

    # Якщо всі дні обрані — це щодня (NULL)
    if len(selected_days) == 7:
        schedule_days = None
    elif selected_days:
        schedule_days = ','.join(str(d) for d in sorted(selected_days))
    else:
        schedule_days = None  # Якщо нічого не обрано — щодня

    async with aiosqlite.connect(DATABASE_PATH) as db:
        await update_habit(db, habit_id, schedule_days=schedule_days)
        habit = await get_habit_by_id(db, habit_id)

    locale = get_locale('uk')
    await callback.answer(locale.HABITS['edit_saved'], show_alert=False)
    await _show_habit_view(callback.message, habit, locale)
    await state.clear()


@router.callback_query(F.data.startswith("habit:set_time:"))
async def callback_habit_set_time(callback: CallbackQuery, state: FSMContext) -> None:
    """
    Встановити новий час нагадування.
    Callback: habit:set_time:{habit_id}:{time}
    """
    parts = callback.data.split(":")
    habit_id = int(parts[2])

    locale = get_locale('uk')

    # Час може містити ":"
    if len(parts) == 4:
        time_value = parts[3]
    else:
        time_value = f"{parts[3]}:{parts[4]}"

    if time_value == "custom":
        await state.update_data(edit_habit_id=habit_id)
        await state.set_state(HabitEdit.new_time)
        await callback.message.edit_text(locale.HABITS['edit_new_time'], parse_mode="HTML")
        await callback.answer()
        return

    new_time = None if time_value == "none" else time_value

    async with aiosqlite.connect(DATABASE_PATH) as db:
        await update_habit(db, habit_id, reminder_time=new_time)
        habit = await get_habit_by_id(db, habit_id)

    await callback.answer(locale.HABITS['edit_saved'], show_alert=False)
    await _show_habit_view(callback.message, habit, locale)
    await state.clear()


@router.callback_query(F.data.startswith("habit:set_duration:"))
async def callback_habit_set_duration(callback: CallbackQuery, state: FSMContext) -> None:
    """
    Встановити нову тривалість.
    Callback: habit:set_duration:{habit_id}:{duration}
    """
    parts = callback.data.split(":")
    habit_id = int(parts[2])
    duration_value = parts[3]

    locale = get_locale('uk')

    if duration_value == "custom":
        await state.update_data(edit_habit_id=habit_id)
        await state.set_state(HabitEdit.new_duration)
        await callback.message.edit_text(locale.HABITS['edit_new_duration'], parse_mode="HTML")
        await callback.answer()
        return

    new_duration = None if duration_value == "none" else int(duration_value)

    async with aiosqlite.connect(DATABASE_PATH) as db:
        await update_habit(db, habit_id, duration_minutes=new_duration)
        habit = await get_habit_by_id(db, habit_id)

    await callback.answer(locale.HABITS['edit_saved'], show_alert=False)
    await _show_habit_view(callback.message, habit, locale)
    await state.clear()


@router.callback_query(F.data.startswith("habit:set_parent:"))
async def callback_habit_set_parent(callback: CallbackQuery, state: FSMContext) -> None:
    """
    Прив'язати звичку до проєкту.
    Callback: habit:set_parent:{habit_id}:{goal_id}
    """
    parts = callback.data.split(":")
    habit_id = int(parts[2])
    parent_value = parts[3]

    new_parent_id = None if parent_value == "none" else int(parent_value)

    async with aiosqlite.connect(DATABASE_PATH) as db:
        await update_habit(db, habit_id, parent_id=new_parent_id)
        habit = await get_habit_by_id(db, habit_id)

    locale = get_locale('uk')
    await callback.answer(locale.HABITS['edit_saved'], show_alert=False)
    await _show_habit_view(callback.message, habit, locale)
    await state.clear()


@router.callback_query(F.data.startswith("habit:stats:"))
async def callback_habit_stats(callback: CallbackQuery) -> None:
    """
    Показати статистику звички.
    Callback: habit:stats:{habit_id}
    """
    habit_id = int(callback.data.split(":")[2])

    async with aiosqlite.connect(DATABASE_PATH) as db:
        habit = await get_habit_by_id(db, habit_id)
        stats = await get_habit_stats(db, habit_id)

    if not habit:
        await callback.answer("❌ Звичку не знайдено", show_alert=True)
        return

    locale = get_locale('uk')

    text = locale.HABITS['stats_template'].format(
        title=habit['title'],
        current_streak=habit.get('current_streak', 0),
        longest_streak=habit.get('longest_streak', 0),
        month_done=stats.get('month_done', 0),
        month_total=stats.get('month_total', 0),
        month_rate=stats.get('month_rate', 0),
        total_done=stats.get('total_done', 0),
    )

    # Кнопка назад
    from aiogram.types import InlineKeyboardMarkup, InlineKeyboardButton
    keyboard = InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="◀️ Назад", callback_data=f"habit:view:{habit_id}")]
    ])

    await callback.message.edit_text(text, reply_markup=keyboard, parse_mode="HTML")
    await callback.answer()


# ═══════════════════════════════════════════════════════════════════════════════
#                         MESSAGE HANDLERS (FSM) — HABITS
# ═══════════════════════════════════════════════════════════════════════════════

@router.message(HabitEdit.new_title)
async def habit_edit_new_title(message: Message, state: FSMContext) -> None:
    """Обробка введення нової назви звички."""
    locale = get_locale('uk')
    data = await state.get_data()
    habit_id = data.get('edit_habit_id')

    if not habit_id:
        await message.answer(locale.ERRORS['general'])
        await state.clear()
        return

    new_title = message.text.strip()

    if not new_title:
        await message.answer(locale.ERRORS['empty_title'])
        return

    async with aiosqlite.connect(DATABASE_PATH) as db:
        await update_habit(db, habit_id, title=new_title)
        habit = await get_habit_by_id(db, habit_id)

    await message.answer(locale.HABITS['edit_saved'])
    await _show_habit_view_message(message, habit, locale)
    await state.clear()


@router.message(HabitEdit.new_time)
async def habit_edit_new_time(message: Message, state: FSMContext) -> None:
    """Обробка введення нового часу."""
    locale = get_locale('uk')
    data = await state.get_data()
    habit_id = data.get('edit_habit_id')

    if not habit_id:
        await message.answer(locale.ERRORS['general'])
        await state.clear()
        return

    text = message.text.strip()

    match = TIME_PATTERN.match(text)
    if not match:
        await message.answer(locale.ERRORS['invalid_time'])
        return

    hour = int(match.group(1))
    minute = int(match.group(2))

    if hour < 0 or hour > 23 or minute < 0 or minute > 59:
        await message.answer(locale.ERRORS['invalid_time'])
        return

    new_time = f"{hour:02d}:{minute:02d}"

    async with aiosqlite.connect(DATABASE_PATH) as db:
        await update_habit(db, habit_id, reminder_time=new_time)
        habit = await get_habit_by_id(db, habit_id)

    await message.answer(locale.HABITS['edit_saved'])
    await _show_habit_view_message(message, habit, locale)
    await state.clear()


@router.message(HabitEdit.new_duration)
async def habit_edit_new_duration(message: Message, state: FSMContext) -> None:
    """Обробка введення нової тривалості."""
    locale = get_locale('uk')
    data = await state.get_data()
    habit_id = data.get('edit_habit_id')

    if not habit_id:
        await message.answer(locale.ERRORS['general'])
        await state.clear()
        return

    text = message.text.strip()

    if text == '-':
        new_duration = None
    else:
        try:
            new_duration = int(text)
            if new_duration <= 0:
                raise ValueError
        except ValueError:
            await message.answer(locale.ERRORS['invalid_number'])
            return

    async with aiosqlite.connect(DATABASE_PATH) as db:
        await update_habit(db, habit_id, duration_minutes=new_duration)
        habit = await get_habit_by_id(db, habit_id)

    await message.answer(locale.HABITS['edit_saved'])
    await _show_habit_view_message(message, habit, locale)
    await state.clear()


# ═══════════════════════════════════════════════════════════════════════════════
#                         HELPER FUNCTIONS — HABITS
# ═══════════════════════════════════════════════════════════════════════════════

async def _show_habit_view(message, habit: dict, locale) -> None:
    """Показати перегляд звички (edit_text версія)."""
    text = _format_habit_view(habit, locale)

    # Перевіряємо чи виконана сьогодні
    async with aiosqlite.connect(DATABASE_PATH) as db:
        is_done = await is_habit_done_today(db, habit['id'])

    keyboard = get_habit_view_keyboard(habit['id'], is_done_today=is_done)
    await message.edit_text(text, reply_markup=keyboard, parse_mode="HTML")


async def _show_habit_view_message(message: Message, habit: dict, locale) -> None:
    """Показати перегляд звички (нове повідомлення)."""
    text = _format_habit_view(habit, locale)

    async with aiosqlite.connect(DATABASE_PATH) as db:
        is_done = await is_habit_done_today(db, habit['id'])

    keyboard = get_habit_view_keyboard(habit['id'], is_done_today=is_done)
    await message.answer(text, reply_markup=keyboard, parse_mode="HTML")


def _format_habit_view(habit: dict, locale) -> str:
    """Форматувати текст перегляду звички."""
    lines = [locale.HABITS['view_title'].format(title=habit['title']), ""]

    # Частота
    schedule_days = habit.get('schedule_days')
    if schedule_days is None:
        freq_text = locale.HABITS['freq_daily']
    elif schedule_days == "0,1,2,3,4":
        freq_text = locale.HABITS['freq_weekdays']
    elif schedule_days == "5,6":
        freq_text = locale.HABITS['freq_weekends']
    else:
        days_map = {0: 'Пн', 1: 'Вт', 2: 'Ср', 3: 'Чт', 4: 'Пт', 5: 'Сб', 6: 'Нд'}
        day_nums = [int(d) for d in schedule_days.split(',') if d.strip().isdigit()]
        days_str = ', '.join(days_map.get(d, '?') for d in day_nums)
        freq_text = locale.HABITS['freq_custom'].format(days=days_str)

    lines.append(locale.HABITS['view_frequency'].format(frequency=freq_text))

    # Час
    reminder_time = habit.get('reminder_time')
    if reminder_time:
        lines.append(locale.HABITS['view_time'].format(time=reminder_time))

    # Тривалість
    duration = habit.get('duration_minutes')
    if duration:
        lines.append(locale.HABITS['view_duration'].format(duration=duration))

    # Серії
    lines.append("")
    lines.append(locale.HABITS['view_streak'].format(streak=habit.get('current_streak', 0)))
    lines.append(locale.HABITS['view_longest'].format(longest=habit.get('longest_streak', 0)))

    # Проєкт
    parent_title = habit.get('parent_title')
    if parent_title:
        lines.append(locale.HABITS['view_parent'].format(parent=parent_title))

    return "\n".join(lines)
