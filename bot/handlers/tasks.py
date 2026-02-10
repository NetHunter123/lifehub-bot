"""
Обробники задач.
LifeHub Bot v4.0
"""

import re
from datetime import date, datetime, timedelta

import aiosqlite
from aiogram import Router, F
from aiogram.types import Message, CallbackQuery
from aiogram.filters import Command
from aiogram.fsm.context import FSMContext

# Старий код (створення, перегляд, видалення)
from bot.database import queries
from bot.states.states import TaskCreation, TaskEdit
from bot.keyboards import tasks as kb
from bot.keyboards.reply import get_main_menu, get_cancel_keyboard
from bot.locales import uk, get_locale

# Новий код (edit handlers)
from bot.config import DATABASE_PATH
from bot.database.queries import (
    get_task_by_id,
    update_task,
    get_goals_by_type,
    get_goals_by_type_db as get_goals_by_type_direct,
)
from bot.keyboards.tasks import (
    get_task_edit_keyboard,
    get_priority_edit_keyboard,
    get_deadline_edit_keyboard,
    get_time_edit_keyboard,
    get_goal_select_keyboard,
    get_task_view_keyboard,
)

router = Router()


DATE_PATTERN = re.compile(r'^(\d{1,2})\.(\d{1,2})(?:\.(\d{4}))?$')
TIME_PATTERN = re.compile(r'^(\d{1,2}):(\d{2})$')

# Безпечне отримання пріоритету (підтримує і int, і string)
PRIORITY_LABELS = ["🔴 Терміново", "🟠 Високий", "🟡 Середній", "🟢 Низький"]
PRIORITY_STR_MAP = {'urgent': 0, 'high': 1, 'medium': 2, 'low': 3}

def _safe_priority(p) -> int:
    """Конвертує будь-який формат пріоритету в int."""
    if isinstance(p, str):
        return PRIORITY_STR_MAP.get(p, 2)
    if isinstance(p, int) and 0 <= p <= 3:
        return p
    return 2

def _priority_label(p) -> str:
    """Повертає мітку пріоритету."""
    return PRIORITY_LABELS[_safe_priority(p)]

# ╔════════════════════════════════════════════════════════════════════════════╗
# ║                              КОМАНДИ                                         ║
# ╚════════════════════════════════════════════════════════════════════════════╝

@router.message(Command("tasks"))
async def cmd_tasks(message: Message, user_id: int = None):
    """Показати задачі на сьогодні."""
    user_id = user_id or message.from_user.id
    tasks = await queries.get_tasks_today(user_id)
    
    if not tasks:
        text = f"{uk.TASKS['title_today']}\n\n{uk.TASKS['empty']}"
        # Клавіатура з кнопкою "Додати" навіть коли список порожній
        from aiogram.utils.keyboard import InlineKeyboardBuilder
        builder = InlineKeyboardBuilder()
        builder.button(text="➕ Додати задачу", callback_data="task:add")
        await message.answer(text, parse_mode="HTML", reply_markup=builder.as_markup())
        return
    
    text = uk.TASKS['title_today'] + "\n\n"
    
    # Групуємо по пріоритету
    priority_groups = {0: [], 1: [], 2: [], 3: []}
    priority_str_map = {'urgent': 0, 'high': 1, 'medium': 2, 'low': 3}
    for task in tasks:
        p = task.get('priority', 2)
        if isinstance(p, str):
            p = priority_str_map.get(p, 2)
        priority_groups.get(p, priority_groups[2]).append(task)
    
    priority_labels = [
        ("🔴 Терміново:", 0),
        ("🟠 Високий:", 1),
        ("🟡 Середній:", 2),
        ("🟢 Низький:", 3),
    ]
    
    for label, priority in priority_labels:
        group_tasks = priority_groups[priority]
        if group_tasks:
            text += f"\n<b>{label}</b>\n"
            for t in group_tasks:
                status = "✅" if t['is_completed'] else "•"
                deadline_str = ""
                if t.get('scheduled_time'):
                    deadline_str = f" — {t['scheduled_time']}"
                elif t.get('deadline'):
                    d = date.fromisoformat(t['deadline'])
                    if d < date.today():
                        deadline_str = " ⚠️ прострочено"
                
                goal_str = ""
                if t.get('goal_title'):
                    goal_str = f" → 📁 {t['goal_title']}"
                
                text += f"  {status} [{t['id']}] {t['title']}{deadline_str}{goal_str}\n"
    
    done = sum(1 for t in tasks if t['is_completed'])
    total = len(tasks)
    text += f"\n{uk.TASKS['completed_count'].format(done=done, total=total)}"
    
    await message.answer(
        text,
        parse_mode="HTML",
        reply_markup=kb.get_tasks_list(tasks)
    )


@router.message(Command("tasks_all"))
async def cmd_tasks_all(message: Message, user_id: int = None):
    """Показати ВСІ активні задачі."""
    user_id = user_id or message.from_user.id
    tasks = await queries.get_tasks_all(user_id, include_completed=False)
    
    if not tasks:
        from aiogram.utils.keyboard import InlineKeyboardBuilder
        builder = InlineKeyboardBuilder()
        builder.button(text="➕ Додати задачу", callback_data="task:add")
        await message.answer(
            "📋 <b>Усі задачі</b>\n\n📭 Активних задач немає.",
            parse_mode="HTML",
            reply_markup=builder.as_markup()
        )
        return
    
    text = f"📋 <b>Усі задачі</b> ({len(tasks)})\n\n"
    
    # Групуємо по пріоритету
    priority_groups = {0: [], 1: [], 2: [], 3: []}
    for task in tasks:
        p = task.get('priority', 2)
        if isinstance(p, str):
            p = {'urgent': 0, 'high': 1, 'medium': 2, 'low': 3}.get(p, 2)
        priority_groups[p].append(task)
    
    priority_labels = [
        ("🔴 Терміново:", 0),
        ("🟠 Високий:", 1),
        ("🟡 Середній:", 2),
        ("🟢 Низький:", 3),
    ]
    
    for label, priority in priority_labels:
        group_tasks = priority_groups[priority]
        if group_tasks:
            text += f"<b>{label}</b>\n"
            for t in group_tasks:
                recurring_str = " 🔄" if t.get('is_recurring') else ""
                deadline_str = ""
                if t.get('deadline') and not t.get('is_recurring'):
                    deadline_str = f" 📅 {t['deadline']}"
                goal_str = ""
                if t.get('goal_title'):
                    goal_str = f" → 📁 {t['goal_title']}"
                text += f"  • [{t['id']}] {t['title']}{recurring_str}{deadline_str}{goal_str}\n"
            text += "\n"
    
    await message.answer(
        text,
        parse_mode="HTML",
        reply_markup=kb.get_tasks_list(tasks)
    )


@router.message(Command("inbox"))
async def cmd_inbox(message: Message):
    """Показати inbox (задачі без дедлайну і проєкту)."""
    user_id = message.from_user.id
    tasks = await queries.get_tasks_inbox(user_id)
    
    if not tasks:
        await message.answer(
            f"{uk.TASKS['title_inbox']}\n\n{uk.TASKS['empty_inbox']}",
            parse_mode="HTML"
        )
        return
    
    text = f"{uk.TASKS['title_inbox']} ({len(tasks)})\n\n"
    
    for task in tasks:
        text += f"• [{task['id']}] {task['title']}\n"
    
    text += "\n<i>Ці задачі потребують планування: дедлайн або прив'язка до проєкту.</i>"
    
    await message.answer(
        text,
        parse_mode="HTML",
        reply_markup=kb.get_tasks_list(tasks)
    )


@router.message(Command("task_add"))
async def cmd_task_add(message: Message, state: FSMContext):
    """Почати створення задачі."""
    await state.clear()
    await state.set_state(TaskCreation.title)
    
    await message.answer(
        uk.TASKS['create_title'],
        parse_mode="HTML",
        reply_markup=get_cancel_keyboard()
    )


# ╔════════════════════════════════════════════════════════════════════════════╗
# ║                         ДІАЛОГ СТВОРЕННЯ                                     ║
# ╚════════════════════════════════════════════════════════════════════════════╝

@router.message(TaskCreation.title)
async def task_title(message: Message, state: FSMContext):
    """Отримуємо назву задачі."""
    if message.text == "❌ Скасувати":
        await state.clear()
        await message.answer(uk.CANCELLED, reply_markup=get_main_menu())
        return
    
    await state.update_data(title=message.text)
    await state.set_state(TaskCreation.priority)
    
    await message.answer(
        uk.TASKS['create_priority'],
        reply_markup=kb.get_priority_keyboard()
    )


@router.callback_query(TaskCreation.priority, F.data.startswith("task:priority:"))
async def task_priority(callback: CallbackQuery, state: FSMContext):
    """Отримуємо пріоритет."""
    priority = int(callback.data.split(":")[-1])
    await state.update_data(priority=priority)
    await state.set_state(TaskCreation.deadline)
    
    await callback.message.edit_text(
        uk.TASKS['create_deadline'],
        reply_markup=kb.get_deadline_keyboard()
    )
    await callback.answer()


@router.callback_query(TaskCreation.deadline, F.data.startswith("task:deadline:"))
async def task_deadline(callback: CallbackQuery, state: FSMContext):
    """Отримуємо дедлайн."""
    deadline_type = callback.data.split(":")[-1]
    
    if deadline_type == "custom":
        await state.set_state(TaskCreation.deadline_custom)
        await callback.message.edit_text(uk.TASKS['create_deadline_custom'])
        await callback.answer()
        return
    
    deadline = None
    if deadline_type == "today":
        deadline = date.today().isoformat()
    elif deadline_type == "tomorrow":
        deadline = (date.today() + timedelta(days=1)).isoformat()
    elif deadline_type == "week":
        deadline = (date.today() + timedelta(days=7)).isoformat()
    
    await state.update_data(deadline=deadline)
    await state.set_state(TaskCreation.time)
    
    await callback.message.edit_text(
        uk.TASKS['create_time'],
        reply_markup=kb.get_time_keyboard()
    )
    await callback.answer()


@router.message(TaskCreation.deadline_custom)
async def task_deadline_custom(message: Message, state: FSMContext):
    """Отримуємо кастомну дату."""
    text = message.text.strip()
    
    try:
        if "." in text:
            parts = text.split(".")
            if len(parts) == 2:
                day, month = parts
                year = date.today().year
            else:
                day, month, year = parts
            
            deadline = date(int(year), int(month), int(day)).isoformat()
        else:
            await message.answer(uk.ERRORS['invalid_date'])
            return
    except ValueError:
        await message.answer(uk.ERRORS['invalid_date'])
        return
    
    await state.update_data(deadline=deadline)
    await state.set_state(TaskCreation.time)
    
    await message.answer(
        uk.TASKS['create_time'],
        reply_markup=kb.get_time_keyboard()
    )


@router.callback_query(TaskCreation.time, F.data.startswith("task:time:"))
async def task_time(callback: CallbackQuery, state: FSMContext):
    """Отримуємо час."""
    time_value = callback.data.replace("task:time:", "")
    
    if time_value == "custom":
        await state.set_state(TaskCreation.time_custom)
        await callback.message.edit_text(uk.TASKS['create_time_custom'])
        await callback.answer()
        return
    
    scheduled_time = None if time_value == "none" else time_value
    await state.update_data(scheduled_time=scheduled_time)
    
    user_id = callback.from_user.id
    projects = await queries.get_projects(user_id)
    
    if projects:
        await state.set_state(TaskCreation.goal)
        await callback.message.edit_text(
            uk.TASKS['create_goal'],
            reply_markup=kb.get_goal_keyboard(projects)
        )
    else:
        await state.set_state(TaskCreation.recurring)
        await callback.message.edit_text(
            uk.TASKS['create_recurring'],
            reply_markup=kb.get_recurring_keyboard()
        )
    
    await callback.answer()


@router.message(TaskCreation.time_custom)
async def task_time_custom(message: Message, state: FSMContext):
    """Отримуємо кастомний час."""
    text = message.text.strip()
    
    try:
        if ":" not in text:
            raise ValueError
        hours, minutes = text.split(":")
        if not (0 <= int(hours) <= 23 and 0 <= int(minutes) <= 59):
            raise ValueError
        scheduled_time = f"{int(hours):02d}:{int(minutes):02d}"
    except ValueError:
        await message.answer(uk.ERRORS['invalid_time'])
        return
    
    await state.update_data(scheduled_time=scheduled_time)
    
    user_id = message.from_user.id
    projects = await queries.get_projects(user_id)
    
    if projects:
        await state.set_state(TaskCreation.goal)
        await message.answer(
            uk.TASKS['create_goal'],
            reply_markup=kb.get_goal_keyboard(projects)
        )
    else:
        await state.set_state(TaskCreation.recurring)
        await message.answer(
            uk.TASKS['create_recurring'],
            reply_markup=kb.get_recurring_keyboard()
        )


@router.callback_query(TaskCreation.goal, F.data.startswith("task:goal:"))
async def task_goal(callback: CallbackQuery, state: FSMContext):
    """Отримуємо прив'язку до проєкту."""
    goal_value = callback.data.replace("task:goal:", "")
    
    goal_id = None if goal_value == "none" else int(goal_value)
    await state.update_data(goal_id=goal_id)
    
    await state.set_state(TaskCreation.recurring)
    await callback.message.edit_text(
        uk.TASKS['create_recurring'],
        reply_markup=kb.get_recurring_keyboard()
    )
    await callback.answer()


@router.callback_query(TaskCreation.recurring, F.data.startswith("task:recurring:"))
async def task_recurring(callback: CallbackQuery, state: FSMContext):
    """Отримуємо тип повторення."""
    recurring_type = callback.data.replace("task:recurring:", "")
    
    if recurring_type == "custom":
        await state.update_data(recurrence_rule="custom", selected_days=[])
        await state.set_state(TaskCreation.recurring_days)
        await callback.message.edit_text(
            uk.TASKS['create_recurring_days'],
            reply_markup=kb.get_weekdays_inline([])
        )
        await callback.answer()
        return
    
    recurrence_rule = None if recurring_type == "none" else recurring_type
    await state.update_data(
        is_recurring=recurrence_rule is not None,
        recurrence_rule=recurrence_rule,
        recurrence_days=None
    )
    
    await _create_task(callback, state)


@router.callback_query(TaskCreation.recurring_days, F.data.startswith("task:day:"))
async def task_select_day(callback: CallbackQuery, state: FSMContext):
    """Вибір дня тижня."""
    day = int(callback.data.replace("task:day:", ""))
    data = await state.get_data()
    selected = data.get('selected_days', [])
    
    if day in selected:
        selected.remove(day)
    else:
        selected.append(day)
    
    await state.update_data(selected_days=selected)
    await callback.message.edit_reply_markup(
        reply_markup=kb.get_weekdays_inline(selected)
    )
    await callback.answer()


@router.callback_query(TaskCreation.recurring_days, F.data == "task:days:done")
async def task_days_done(callback: CallbackQuery, state: FSMContext):
    """Завершення вибору днів."""
    data = await state.get_data()
    selected = data.get('selected_days', [])
    
    if not selected:
        await callback.answer("⚠️ Обери хоча б один день", show_alert=True)
        return
    
    recurrence_days = ",".join(str(d) for d in sorted(selected))
    await state.update_data(
        is_recurring=True,
        recurrence_rule="custom",
        recurrence_days=recurrence_days
    )
    
    await _create_task(callback, state)


async def _create_task(callback: CallbackQuery, state: FSMContext):
    """Фінальне створення задачі."""
    data = await state.get_data()
    user_id = callback.from_user.id
    
    task_id = await queries.create_task(
        user_id=user_id,
        title=data['title'],
        priority=data.get('priority', 2),
        deadline=data.get('deadline'),
        scheduled_time=data.get('scheduled_time'),
        goal_id=data.get('goal_id'),
        is_recurring=data.get('is_recurring', False),
        recurrence_rule=data.get('recurrence_rule'),
        recurrence_days=data.get('recurrence_days'),
    )
    
    await state.clear()
    
    priority_labels = ["🔴 Терміново", "🟠 Високий", "🟡 Середній", "🟢 Низький"]
    deadline_str = data.get('deadline', 'Без дедлайну') or 'Без дедлайну'
    time_str = data.get('scheduled_time', 'Без часу') or 'Без часу'
    
    goal_str = "Без проєкту"
    if data.get('goal_id'):
        goal = await queries.get_goal_by_id(data['goal_id'], user_id)
        if goal:
            goal_str = goal['title']
    
    recurring_str = "Ні"
    if data.get('is_recurring'):
        rule = data.get('recurrence_rule')
        if rule == 'daily':
            recurring_str = "Щодня"
        elif rule == 'weekdays':
            recurring_str = "По буднях"
        elif rule == 'custom':
            days = data.get('recurrence_days', '')
            day_names = {1: 'Пн', 2: 'Вт', 3: 'Ср', 4: 'Чт', 5: 'Пт', 6: 'Сб', 7: 'Нд'}
            recurring_str = ", ".join(day_names.get(int(d), d) for d in days.split(","))
    
    text = uk.TASKS['create_confirm'].format(
        title=data['title'],
        priority=priority_labels[data.get('priority', 2)],
        deadline=deadline_str,
        time=time_str,
        goal=goal_str,
        recurring=recurring_str
    )
    
    # Inline кнопки "що далі?"
    from bot.keyboards.common import get_after_task_created
    next_kb = get_after_task_created(goal_id=data.get('goal_id'))
    
    await callback.message.edit_text(text, parse_mode="HTML", reply_markup=next_kb)
    
    # Повертаємо головне ReplyKeyboard меню
    await callback.message.answer(
        "👆 Обери наступну дію або повернись до меню:",
        reply_markup=get_main_menu()
    )
    await callback.answer("✅ Задачу створено!")


# ╔════════════════════════════════════════════════════════════════════════════╗
# ║                            CALLBACK ACTIONS                                  ║
# ╚════════════════════════════════════════════════════════════════════════════╝

@router.callback_query(F.data == "task:add")
async def callback_task_add(callback: CallbackQuery, state: FSMContext):
    """Додати задачу через inline."""
    await state.clear()
    await state.set_state(TaskCreation.title)
    
    await callback.message.answer(
        uk.TASKS['create_title'],
        parse_mode="HTML",
        reply_markup=get_cancel_keyboard()
    )
    await callback.answer()


@router.callback_query(F.data.startswith("task:add:goal:"))
async def callback_task_add_to_goal(callback: CallbackQuery, state: FSMContext):
    """Додати задачу прив'язану до конкретного проєкту."""
    goal_id = int(callback.data.split(":")[-1])
    user_id = callback.from_user.id
    
    goal = await queries.get_goal_by_id(goal_id, user_id)
    goal_title = goal['title'] if goal else 'Проєкт'
    
    await state.clear()
    # Зберігаємо goal_id щоб пропустити крок вибору проєкту
    await state.update_data(goal_id=goal_id)
    await state.set_state(TaskCreation.title)
    
    await callback.message.answer(
        f"📁 Проєкт: <b>{goal_title}</b>\n\n{uk.TASKS['create_title']}",
        parse_mode="HTML",
        reply_markup=get_cancel_keyboard()
    )
    await callback.answer()


@router.callback_query(F.data == "tasks:list")
async def callback_tasks_list(callback: CallbackQuery):
    """Повернутись до списку задач."""
    await cmd_tasks(callback.message, user_id=callback.from_user.id)
    await callback.answer()


@router.callback_query(F.data.startswith("task:done:"))
async def callback_task_done(callback: CallbackQuery):
    """Позначити задачу виконаною."""
    task_id = int(callback.data.split(":")[-1])
    user_id = callback.from_user.id
    
    success = await queries.complete_task(task_id, user_id)
    
    if success:
        task = await queries.get_task_by_id_standalone(task_id, user_id)
        await callback.answer(
            uk.TASKS['marked_done'].format(title=task['title'] if task else ''),
            show_alert=True
        )
        await cmd_tasks(callback.message, user_id=callback.from_user.id)
    else:
        await callback.answer("❌ Помилка", show_alert=True)


@router.callback_query(F.data.startswith("task:undone:"))
async def callback_task_undone(callback: CallbackQuery):
    """Скасувати виконання задачі."""
    task_id = int(callback.data.split(":")[-1])
    user_id = callback.from_user.id
    
    success = await queries.uncomplete_task(task_id, user_id)
    
    if success:
        await callback.answer("↩️ Задачу повернуто")
        await cmd_tasks(callback.message, user_id=callback.from_user.id)
    else:
        await callback.answer("❌ Помилка", show_alert=True)


@router.callback_query(F.data.startswith("task:view:"))
async def callback_task_view(callback: CallbackQuery):
    """Переглянути деталі задачі."""
    task_id = int(callback.data.split(":")[-1])
    user_id = callback.from_user.id
    
    task = await queries.get_task_by_id_standalone(task_id, user_id)
    
    if not task:
        await callback.answer(uk.TASKS['not_found'], show_alert=True)
        return
    
    priority_labels = ["🔴 Терміново", "🟠 Високий", "🟡 Середній", "🟢 Низький"]
    priority_str_map = {'urgent': 0, 'high': 1, 'medium': 2, 'low': 3}
    status = "✅ Виконано" if task['is_completed'] else "⬜ Активна"
    
    p = task.get('priority', 2)
    if isinstance(p, str):
        p = priority_str_map.get(p, 2)
    p_label = priority_labels[p] if isinstance(p, int) and 0 <= p <= 3 else "🟡 Середній"
    
    text = f"""
📋 <b>{task['title']}</b>

📊 Статус: {status}
🎯 Пріоритет: {p_label}
📅 Дедлайн: {task.get('deadline') or 'Без дедлайну'}
⏰ Час: {task.get('scheduled_time') or 'Без часу'}
"""
    
    if task.get('goal_title'):
        text += f"📁 Проєкт: {task['goal_title']}\n"
    
    if task.get('is_recurring'):
        text += f"🔄 Повторення: {task.get('recurrence_rule')}\n"
    
    await callback.message.edit_text(
        text,
        parse_mode="HTML",
        reply_markup=kb.get_task_view_keyboard(task_id, task['is_completed'])
    )
    await callback.answer()


@router.callback_query(F.data.startswith("task:delete:"))
async def callback_task_delete(callback: CallbackQuery):
    """Підтвердження видалення."""
    task_id = int(callback.data.split(":")[-1])
    
    await callback.message.edit_text(
        "🗑 <b>Видалити задачу?</b>\n\nЦю дію неможливо скасувати.",
        parse_mode="HTML",
        reply_markup=kb.get_delete_confirm(task_id)
    )
    await callback.answer()


@router.callback_query(F.data.startswith("task:delete_confirm:"))
async def callback_task_delete_confirm(callback: CallbackQuery):
    """Фінальне видалення."""
    task_id = int(callback.data.split(":")[-1])
    user_id = callback.from_user.id
    
    success = await queries.delete_task(task_id, user_id)
    
    if success:
        await callback.message.edit_text(uk.TASKS['deleted'])
        await callback.answer("🗑 Видалено")
    else:
        await callback.answer("❌ Помилка", show_alert=True)


@router.callback_query(F.data.startswith("tasks:page:"))
async def callback_tasks_page(callback: CallbackQuery):
    """Пагінація списку задач."""
    page_str = callback.data.split(":")[-1]
    
    if page_str == "current":
        await callback.answer()
        return
    
    page = int(page_str)
    user_id = callback.from_user.id
    tasks = await queries.get_tasks_today(user_id)
    
    await callback.message.edit_reply_markup(
        reply_markup=kb.get_tasks_list(tasks, page=page)
    )
    await callback.answer()

# ═══════════════════════════════════════════════════════════════════════════════
#                         EDIT HANDLERS FOR TASKS
# ═══════════════════════════════════════════════════════════════════════════════

@router.callback_query(F.data.startswith("task:edit:"))
async def callback_task_edit(callback: CallbackQuery, state: FSMContext) -> None:
    """
    Відкрити меню редагування задачі.
    Callback: task:edit:{task_id}
    """
    await state.clear()  # Очищуємо попередній стан

    task_id = int(callback.data.split(":")[2])

    # Отримуємо задачу
    async with aiosqlite.connect(DATABASE_PATH) as db:
        task = await get_task_by_id(db, task_id)

    if not task:
        await callback.answer("❌ Задачу не знайдено", show_alert=True)
        return

    # Зберігаємо task_id в стані для подальшого використання
    await state.update_data(edit_task_id=task_id)

    # Формуємо текст
    locale = get_locale('uk')  # TODO: отримати мову користувача
    text = locale.TASKS['edit_title'].format(title=task['title'])
    text += locale.TASKS['edit_select_field']

    # Клавіатура редагування
    keyboard = get_task_edit_keyboard(task_id, is_recurring=task.get('is_recurring', False))

    await callback.message.edit_text(text, reply_markup=keyboard, parse_mode="HTML")
    await callback.answer()

@router.callback_query(F.data.startswith("task:edit_field:"))
async def callback_task_edit_field(callback: CallbackQuery, state: FSMContext) -> None:
    """
    Обробка вибору поля для редагування.
    Callback: task:edit_field:{task_id}:{field}
    """
    parts = callback.data.split(":")
    task_id = int(parts[2])
    field = parts[3]

    locale = get_locale('uk')

    # Отримуємо задачу щоб показати поточне значення
    async with aiosqlite.connect(DATABASE_PATH) as db:
        task = await get_task_by_id(db, task_id)

    if not task:
        await callback.answer("❌ Задачу не знайдено", show_alert=True)
        return

    # Зберігаємо дані в стані
    await state.update_data(edit_task_id=task_id, edit_field=field)

    if field == "title":
        await state.set_state(TaskEdit.new_title)
        await callback.message.edit_text(
            f"📝 <b>Редагування назви</b>\n\n"
            f"Поточна: <i>{task['title']}</i>\n\n"
            f"Введіть нову назву:",
            parse_mode="HTML"
        )

    elif field == "priority":
        current = _priority_label(task.get('priority', 2))
        keyboard = get_priority_edit_keyboard(task_id)
        await callback.message.edit_text(
            f"🎯 <b>Редагування пріоритету</b>\n\n"
            f"Поточний: {current}\n\n"
            f"Оберіть новий:",
            reply_markup=keyboard,
            parse_mode="HTML"
        )

    elif field == "deadline":
        current = task.get('deadline') or 'Без дедлайну'
        keyboard = get_deadline_edit_keyboard(task_id)
        await callback.message.edit_text(
            f"📅 <b>Редагування дедлайну</b>\n\n"
            f"Поточний: {current}\n\n"
            f"Оберіть новий:",
            reply_markup=keyboard,
            parse_mode="HTML"
        )

    elif field == "time":
        current = task.get('scheduled_time') or 'Без часу'
        keyboard = get_time_edit_keyboard(task_id)
        await callback.message.edit_text(
            f"⏰ <b>Редагування часу</b>\n\n"
            f"Поточний: {current}\n\n"
            f"Оберіть новий:",
            reply_markup=keyboard,
            parse_mode="HTML"
        )

    elif field == "goal":
        current = task.get('goal_title') or 'Без проєкту'
        user_id = callback.from_user.id
        async with aiosqlite.connect(DATABASE_PATH) as db:
            projects = await get_goals_by_type_direct(db, user_id, 'project')

        projects_list = [{'id': p['id'], 'title': p['title']} for p in projects]
        keyboard = get_goal_select_keyboard(task_id, projects_list)

        await callback.message.edit_text(
            f"📁 <b>Редагування проєкту</b>\n\n"
            f"Поточний: {current}\n\n"
            f"Оберіть новий:",
            reply_markup=keyboard,
            parse_mode="HTML"
        )

    await callback.answer()

@router.callback_query(F.data.startswith("task:set_priority:"))
async def callback_task_set_priority(callback: CallbackQuery, state: FSMContext) -> None:
    """
    Встановити новий пріоритет.
    Callback: task:set_priority:{task_id}:{priority}
    """
    parts = callback.data.split(":")
    task_id = int(parts[2])
    priority = parts[3]

    # Маппінг пріоритетів → завжди int
    priority_map = {
        'urgent': 0,
        'high': 1,
        'medium': 2,
        'low': 3,
        'none': 2  # default medium
    }

    new_priority = priority_map.get(priority, 2)

    # Оновлюємо в базі
    async with aiosqlite.connect(DATABASE_PATH) as db:
        await update_task(db, task_id, priority=new_priority)
        task = await get_task_by_id(db, task_id)

    locale = get_locale('uk')
    await callback.answer(locale.TASKS['edit_saved'], show_alert=False)

    # Повертаємось до перегляду задачі
    await _show_task_view(callback.message, task, locale, edit_mode=True)
    await state.clear()

@router.callback_query(F.data.startswith("task:set_deadline:"))
async def callback_task_set_deadline(callback: CallbackQuery, state: FSMContext) -> None:
    """
    Встановити новий дедлайн.
    Callback: task:set_deadline:{task_id}:{deadline_type}
    """
    parts = callback.data.split(":")
    task_id = int(parts[2])
    deadline_type = parts[3]

    locale = get_locale('uk')

    if deadline_type == "custom":
        # Потрібен текстовий ввід
        await state.update_data(edit_task_id=task_id)
        await state.set_state(TaskEdit.new_deadline)
        await callback.message.edit_text(
            locale.TASKS['edit_new_deadline'],
            parse_mode="HTML"
        )
        await callback.answer()
        return

    # Обчислюємо дату
    today = datetime.now().date()

    if deadline_type == "today":
        new_deadline = today
    elif deadline_type == "tomorrow":
        new_deadline = today + timedelta(days=1)
    elif deadline_type == "week":
        # Кінець тижня (неділя)
        days_until_sunday = 6 - today.weekday()
        new_deadline = today + timedelta(days=days_until_sunday)
    elif deadline_type == "month":
        # Кінець місяця
        if today.month == 12:
            new_deadline = today.replace(year=today.year + 1, month=1, day=1) - timedelta(days=1)
        else:
            new_deadline = today.replace(month=today.month + 1, day=1) - timedelta(days=1)
    elif deadline_type == "none":
        new_deadline = None
    else:
        new_deadline = None

    # Оновлюємо в базі
    async with aiosqlite.connect(DATABASE_PATH) as db:
        deadline_str = new_deadline.isoformat() if new_deadline else None
        await update_task(db, task_id, deadline=deadline_str)
        task = await get_task_by_id(db, task_id)

    await callback.answer(locale.TASKS['edit_saved'], show_alert=False)

    # Повертаємось до перегляду
    await _show_task_view(callback.message, task, locale, edit_mode=True)
    await state.clear()

@router.callback_query(F.data.startswith("task:set_time:"))
async def callback_task_set_time(callback: CallbackQuery, state: FSMContext) -> None:
    """
    Встановити новий час.
    Callback: task:set_time:{task_id}:{time}
    """
    parts = callback.data.split(":")
    task_id = int(parts[2])

    locale = get_locale('uk')

    # Час може містити ":" тому обробляємо окремо
    if len(parts) == 4:
        time_value = parts[3]
    else:
        # Формат task:set_time:123:08:00
        time_value = f"{parts[3]}:{parts[4]}"

    if time_value == "custom":
        # Потрібен текстовий ввід
        await state.update_data(edit_task_id=task_id)
        await state.set_state(TaskEdit.new_time)
        await callback.message.edit_text(
            locale.TASKS['edit_new_time'],
            parse_mode="HTML"
        )
        await callback.answer()
        return

    if time_value == "none":
        new_time = None
    else:
        new_time = time_value

    # Оновлюємо в базі
    async with aiosqlite.connect(DATABASE_PATH) as db:
        await update_task(db, task_id, scheduled_time=new_time)
        task = await get_task_by_id(db, task_id)

    await callback.answer(locale.TASKS['edit_saved'], show_alert=False)

    # Повертаємось до перегляду
    await _show_task_view(callback.message, task, locale, edit_mode=True)
    await state.clear()

@router.callback_query(F.data.startswith("task:set_goal:"))
async def callback_task_set_goal(callback: CallbackQuery, state: FSMContext) -> None:
    """
    Прив'язати задачу до проєкту.
    Callback: task:set_goal:{task_id}:{goal_id}
    """
    parts = callback.data.split(":")
    task_id = int(parts[2])
    goal_value = parts[3]

    new_goal_id = None if goal_value == "none" else int(goal_value)

    # Оновлюємо в базі
    async with aiosqlite.connect(DATABASE_PATH) as db:
        await update_task(db, task_id, goal_id=new_goal_id)
        task = await get_task_by_id(db, task_id)

    locale = get_locale('uk')
    await callback.answer(locale.TASKS['edit_saved'], show_alert=False)

    # Повертаємось до перегляду
    await _show_task_view(callback.message, task, locale, edit_mode=True)
    await state.clear()

# ═══════════════════════════════════════════════════════════════════════════════
#                         MESSAGE HANDLERS (FSM)
# ═══════════════════════════════════════════════════════════════════════════════

@router.message(TaskEdit.new_title)
async def task_edit_new_title(message: Message, state: FSMContext) -> None:
    """
    Обробка введення нової назви задачі.
    """
    locale = get_locale('uk')
    data = await state.get_data()
    task_id = data.get('edit_task_id')

    if not task_id:
        await message.answer(locale.ERRORS['general'])
        await state.clear()
        return

    new_title = message.text.strip()

    # Валідація
    if not new_title or len(new_title) < 1:
        await message.answer(locale.ERRORS['empty_title'])
        return

    # Оновлюємо в базі
    async with aiosqlite.connect(DATABASE_PATH) as db:
        await update_task(db, task_id, title=new_title)
        task = await get_task_by_id(db, task_id)

    await state.clear()

    if task:
        status = "✅ Виконано" if task['is_completed'] else "⬜ Активна"
        
        text = f"✅ <b>Зміни збережено!</b>\n\n"
        text += f"📋 <b>{task['title']}</b>\n\n"
        text += f"📊 Статус: {status}\n"
        text += f"🎯 Пріоритет: {_priority_label(task.get('priority', 2))}\n"
        text += f"📅 Дедлайн: {task.get('deadline') or 'Без дедлайну'}\n"
        text += f"⏰ Час: {task.get('scheduled_time') or 'Без часу'}\n"
        text += f"📁 Проєкт: {task.get('goal_title', '—')}\n"
        
        await message.answer(
            text,
            parse_mode="HTML",
            reply_markup=kb.get_task_view_keyboard(task_id, task['is_completed'])
        )
    else:
        await message.answer(locale.TASKS['edit_saved'])
    
    # Повертаємо головне меню
    await message.answer("👆 Обери дію:", reply_markup=get_main_menu())

@router.message(TaskEdit.new_deadline)
async def task_edit_new_deadline(message: Message, state: FSMContext) -> None:
    """
    Обробка введення нової дати дедлайну.
    Формат: DD.MM або DD.MM.YYYY
    """
    locale = get_locale('uk')
    data = await state.get_data()
    task_id = data.get('edit_task_id')

    if not task_id:
        await message.answer(locale.ERRORS['general'])
        await state.clear()
        return

    text = message.text.strip()

    # Парсинг дати
    match = DATE_PATTERN.match(text)
    if not match:
        await message.answer(locale.ERRORS['invalid_date'])
        return

    day = int(match.group(1))
    month = int(match.group(2))
    year = int(match.group(3)) if match.group(3) else datetime.now().year

    # Валідація дати
    try:
        new_date = datetime(year, month, day).date()
    except ValueError:
        await message.answer(locale.ERRORS['invalid_date'])
        return

    # Перевірка що дата не в минулому
    if new_date < datetime.now().date():
        await message.answer(locale.ERRORS['past_date'])
        return

    # Оновлюємо в базі
    async with aiosqlite.connect(DATABASE_PATH) as db:
        await update_task(db, task_id, deadline=new_date.isoformat())
        task = await get_task_by_id(db, task_id)

    await message.answer(locale.TASKS['edit_saved'])

    # Показуємо оновлену задачу
    await _show_task_view_message(message, task, locale)
    await state.clear()

@router.message(TaskEdit.new_time)
async def task_edit_new_time(message: Message, state: FSMContext) -> None:
    """
    Обробка введення нового часу.
    Формат: HH:MM
    """
    locale = get_locale('uk')
    data = await state.get_data()
    task_id = data.get('edit_task_id')

    if not task_id:
        await message.answer(locale.ERRORS['general'])
        await state.clear()
        return

    text = message.text.strip()

    # Парсинг часу
    match = TIME_PATTERN.match(text)
    if not match:
        await message.answer(locale.ERRORS['invalid_time'])
        return

    hour = int(match.group(1))
    minute = int(match.group(2))

    # Валідація часу
    if hour < 0 or hour > 23 or minute < 0 or minute > 59:
        await message.answer(locale.ERRORS['invalid_time'])
        return

    new_time = f"{hour:02d}:{minute:02d}"

    # Оновлюємо в базі
    async with aiosqlite.connect(DATABASE_PATH) as db:
        await update_task(db, task_id, scheduled_time=new_time)
        task = await get_task_by_id(db, task_id)

    await message.answer(locale.TASKS['edit_saved'])

    # Показуємо оновлену задачу
    await _show_task_view_message(message, task, locale)
    await state.clear()

# ═══════════════════════════════════════════════════════════════════════════════
#                         HELPER FUNCTIONS
# ═══════════════════════════════════════════════════════════════════════════════

async def _show_task_view(message, task: dict, locale, edit_mode: bool = False) -> None:
    """
    Показати перегляд задачі (edit_text версія).

    Args:
        message: Message об'єкт для редагування
        task: Словник з даними задачі
        locale: Модуль локалізації
        edit_mode: Чи редагувати повідомлення (True) чи відправити нове (False)
    """
    text = _format_task_view(task, locale)
    keyboard = get_task_view_keyboard(task['id'], is_done=task.get('is_completed', False))

    await message.edit_text(text, reply_markup=keyboard, parse_mode="HTML")

async def _show_task_view_message(message: Message, task: dict, locale) -> None:
    """
    Показати перегляд задачі (нове повідомлення).

    Args:
        message: Message об'єкт
        task: Словник з даними задачі
        locale: Модуль локалізації
    """
    text = _format_task_view(task, locale)
    keyboard = get_task_view_keyboard(task['id'], is_done=task.get('is_completed', False))

    await message.answer(text, reply_markup=keyboard, parse_mode="HTML")

def _format_task_view(task: dict, locale) -> str:
    """
    Форматувати текст перегляду задачі.

    Args:
        task: Словник з даними задачі
        locale: Модуль локалізації

    Returns:
        Відформатований текст
    """
    lines = []

    # Назва
    lines.append(locale.TASKS['view_title'].format(title=task['title']))
    lines.append("")  # Порожній рядок

    # Пріоритет
    priority_names = {
        'urgent': locale.TASKS['priority_urgent'],
        'high': locale.TASKS['priority_high'],
        'medium': locale.TASKS['priority_medium'],
        'low': locale.TASKS['priority_low'],
        0: locale.TASKS['priority_urgent'],
        1: locale.TASKS['priority_high'],
        2: locale.TASKS['priority_medium'],
        3: locale.TASKS['priority_low'],
        None: locale.TASKS['priority_none'],
    }
    priority_text = priority_names.get(task.get('priority'), locale.TASKS['priority_medium'])
    lines.append(locale.TASKS['view_priority'].format(priority=priority_text))

    # Дедлайн
    deadline = task.get('deadline')
    if deadline:
        # Форматуємо дату
        try:
            deadline_date = datetime.fromisoformat(deadline).strftime("%d.%m.%Y")
        except:
            deadline_date = deadline
        lines.append(locale.TASKS['view_deadline'].format(deadline=deadline_date))
    else:
        lines.append(locale.TASKS['view_deadline'].format(deadline="—"))

    # Час
    scheduled_time = task.get('scheduled_time')
    if scheduled_time:
        lines.append(locale.TASKS['view_time'].format(time=scheduled_time))
    else:
        lines.append(locale.TASKS['view_time'].format(time="—"))

    # Проєкт
    goal_title = task.get('goal_title', '—')
    lines.append(locale.TASKS['view_goal'].format(goal=goal_title))

    return "\n".join(lines)

