"""
Обробники цілей: project, target, metric.
LifeHub Bot v4.0

ВАЖЛИВО: Habits — в окремому файлі handlers/habits.py!
Goals тут: тільки project, target, metric.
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
from bot.states.states import GoalCreation, GoalEdit, GoalEntry
from bot.keyboards import goals as kb
from bot.keyboards.reply import get_main_menu, get_cancel_keyboard, get_skip_cancel_keyboard
from bot.locales import uk, get_locale

# Новий код (edit handlers) — db-варіанти функцій
from bot.config import DATABASE_PATH
from bot.database.queries import (
    get_goal_by_id_db as get_goal_by_id_direct,
    get_all_goals_db as get_all_goals_direct,
    get_goals_by_type_db as get_goals_by_type_direct,
    update_goal_db as update_goal_direct,
)
from bot.keyboards.goals import (
    get_goal_edit_keyboard,
    get_tags_edit_keyboard,
    get_goals_filter_keyboard,
    get_goal_view_keyboard,
    get_deadline_goal_keyboard,
)

router = Router()

DATE_PATTERN = re.compile(r'^(\d{1,2})\.(\d{1,2})(?:\.(\d{4}))?$')
RANGE_PATTERN = re.compile(r'^(\d+(?:\.\d+)?)\s*-\s*(\d+(?:\.\d+)?)$')


# ╔════════════════════════════════════════════════════════════════════════════╗
# ║                              КОМАНДИ                                         ║
# ╚════════════════════════════════════════════════════════════════════════════╝

@router.message(Command("goals"))
async def cmd_goals(message: Message, user_id: int = None):
    """Показати всі цілі (project, target, metric) деревом."""
    user_id = user_id or message.from_user.id
    all_goals = await queries.get_all_goals(user_id, status='active')
    
    # Фільтруємо тільки project, target, metric (habits окремо)
    goals = [g for g in all_goals if g['goal_type'] in ('project', 'target', 'metric')]
    
    if not goals:
        from aiogram.utils.keyboard import InlineKeyboardBuilder
        builder = InlineKeyboardBuilder()
        builder.button(text="➕ Додати ціль", callback_data="goal:add")
        await message.answer(
            f"{uk.GOALS['title_all']}\n\n{uk.GOALS['empty']}",
            parse_mode="HTML",
            reply_markup=builder.as_markup()
        )
        return
    
    # Будуємо дерево: root goals (без parent або parent — не project)
    goals_by_id = {g['id']: g for g in goals}
    root_goals = []
    children_map = {}  # parent_id → [children]
    
    for g in goals:
        pid = g.get('parent_id')
        if pid and pid in goals_by_id:
            children_map.setdefault(pid, []).append(g)
        else:
            root_goals.append(g)
    
    text = uk.GOALS['title_all'] + "\n\n"
    
    type_emojis = {'project': '📁', 'target': '🎯', 'metric': '📊'}
    
    def _render_goal(goal, depth=0):
        """Рендерить ціль з відступом для дерева."""
        nonlocal text
        indent = "  " * depth + ("├ " if depth > 0 else "")
        emoji = type_emojis.get(goal['goal_type'], '📌')
        
        if goal['goal_type'] == 'project':
            progress = goal.get('progress', 0)
            text += f"{indent}{emoji} <b>[{goal['id']}] {goal['title']}</b> — {progress}%\n"
        elif goal['goal_type'] == 'target':
            current = goal.get('current_value', 0) or 0
            target = goal.get('target_value', 1) or 1
            unit = goal.get('unit', '')
            text += f"{indent}{emoji} [{goal['id']}] {goal['title']} — {current}/{target} {unit}\n"
        elif goal['goal_type'] == 'metric':
            min_v = goal.get('target_min') or '?'
            max_v = goal.get('target_max') or '?'
            text += f"{indent}{emoji} [{goal['id']}] {goal['title']} ({min_v}-{max_v})\n"
        
        # Рекурсивно рендерити дітей
        for child in children_map.get(goal['id'], []):
            _render_goal(child, depth + 1)
    
    for g in root_goals:
        _render_goal(g)
        text += "\n"
    
    await message.answer(
        text,
        parse_mode="HTML",
        reply_markup=kb.get_goals_list(goals)
    )


@router.message(Command("goal_add"))
async def cmd_goal_add(message: Message, state: FSMContext):
    """Почати створення цілі."""
    await state.clear()
    await state.set_state(GoalCreation.title)
    
    await message.answer(
        uk.GOALS['create_title'],
        parse_mode="HTML",
        reply_markup=get_cancel_keyboard()
    )


# ╔════════════════════════════════════════════════════════════════════════════╗
# ║                         ДІАЛОГ СТВОРЕННЯ                                     ║
# ╚════════════════════════════════════════════════════════════════════════════╝

@router.message(GoalCreation.title)
async def goal_title(message: Message, state: FSMContext):
    """Отримуємо назву цілі."""
    if message.text == "❌ Скасувати":
        await state.clear()
        await message.answer(uk.CANCELLED, reply_markup=get_main_menu())
        return
    
    await state.update_data(title=message.text)
    await state.set_state(GoalCreation.goal_type)
    
    await message.answer(
        uk.GOALS['create_type'],
        reply_markup=kb.get_goal_type_keyboard()
    )


@router.callback_query(GoalCreation.goal_type, F.data.startswith("goal:type:"))
async def goal_type(callback: CallbackQuery, state: FSMContext):
    """Отримуємо тип цілі."""
    goal_type = callback.data.replace("goal:type:", "")
    await state.update_data(goal_type=goal_type)
    
    if goal_type == "target":
        # Для Target — питаємо target_value
        await state.set_state(GoalCreation.target_value)
        await callback.message.edit_text(uk.GOALS['create_target_value'])
    elif goal_type == "metric":
        # Для Metric — питаємо range
        await state.set_state(GoalCreation.target_range)
        await callback.message.edit_text(uk.GOALS['create_target_range'])
    else:
        # Для Project — питаємо опис
        await state.set_state(GoalCreation.description)
        await callback.message.edit_text(
            uk.GOALS['create_description'],
            reply_markup=None
        )
        await callback.message.answer(
            "Введи опис або натисни кнопку:",
            reply_markup=get_skip_cancel_keyboard()
        )
    
    await callback.answer()


@router.message(GoalCreation.target_value)
async def goal_target_value(message: Message, state: FSMContext):
    """Отримуємо цільове значення для Target."""
    if message.text == "❌ Скасувати":
        await state.clear()
        await message.answer(uk.CANCELLED, reply_markup=get_main_menu())
        return
    
    try:
        target_value = float(message.text.replace(",", "."))
    except ValueError:
        await message.answer(uk.ERRORS['invalid_number'])
        return
    
    await state.update_data(target_value=target_value)
    await state.set_state(GoalCreation.unit)
    
    await message.answer(uk.GOALS['create_unit'])


@router.message(GoalCreation.unit)
async def goal_unit(message: Message, state: FSMContext):
    """Отримуємо одиницю виміру."""
    if message.text == "❌ Скасувати":
        await state.clear()
        await message.answer(uk.CANCELLED, reply_markup=get_main_menu())
        return
    
    await state.update_data(unit=message.text)
    await state.set_state(GoalCreation.deadline)
    
    await message.answer(
        uk.GOALS['create_deadline'],
        reply_markup=kb.get_deadline_keyboard()
    )


@router.message(GoalCreation.target_range)
async def goal_target_range(message: Message, state: FSMContext):
    """Отримуємо діапазон для Metric."""
    if message.text == "❌ Скасувати":
        await state.clear()
        await message.answer(uk.CANCELLED, reply_markup=get_main_menu())
        return
    
    try:
        if "-" in message.text:
            parts = message.text.split("-")
            target_min = float(parts[0].strip().replace(",", "."))
            target_max = float(parts[1].strip().replace(",", "."))
        else:
            await message.answer("❌ Введи діапазон у форматі МІН-МАКС (наприклад: 73-77)")
            return
    except (ValueError, IndexError):
        await message.answer("❌ Введи діапазон у форматі МІН-МАКС (наприклад: 73-77)")
        return
    
    await state.update_data(target_min=target_min, target_max=target_max)
    await state.set_state(GoalCreation.deadline)
    
    await message.answer(
        uk.GOALS['create_deadline'],
        reply_markup=kb.get_deadline_keyboard()
    )


@router.message(GoalCreation.description)
async def goal_description(message: Message, state: FSMContext):
    """Отримуємо опис."""
    if message.text == "❌ Скасувати":
        await state.clear()
        await message.answer(uk.CANCELLED, reply_markup=get_main_menu())
        return
    
    description = None if message.text == "⏭ Пропустити" else message.text
    await state.update_data(description=description)
    await state.set_state(GoalCreation.deadline)
    
    await message.answer(
        uk.GOALS['create_deadline'],
        reply_markup=kb.get_deadline_keyboard()
    )


@router.callback_query(GoalCreation.deadline, F.data.startswith("goal:deadline:"))
async def goal_deadline(callback: CallbackQuery, state: FSMContext):
    """Отримуємо дедлайн."""
    deadline_type = callback.data.replace("goal:deadline:", "")
    
    if deadline_type == "custom":
        await state.set_state(GoalCreation.deadline_custom)
        await callback.message.edit_text("📅 Введи дату (ДД.ММ.РРРР):")
        await callback.answer()
        return
    
    deadline = None
    today = date.today()
    
    if deadline_type == "month":
        # Кінець поточного місяця
        next_month = today.replace(day=28) + timedelta(days=4)
        deadline = (next_month - timedelta(days=next_month.day)).isoformat()
    elif deadline_type == "quarter":
        # Кінець кварталу
        quarter_end_month = ((today.month - 1) // 3 + 1) * 3
        if quarter_end_month > 12:
            quarter_end_month = 12
        deadline = date(today.year, quarter_end_month, 28).isoformat()
    elif deadline_type == "year":
        deadline = date(today.year, 12, 31).isoformat()
    
    await state.update_data(deadline=deadline)
    
    # Перевіряємо чи є проєкти для вибору батьківського
    user_id = callback.from_user.id
    projects = await queries.get_projects(user_id)
    
    data = await state.get_data()
    # Якщо parent_id вже обраний (створення через "➕ Додати ціль" в проєкті) — пропускаємо
    if data.get('parent_id'):
        await state.set_state(GoalCreation.domain_tags)
        await callback.message.edit_text(
            uk.GOALS['create_tags'],
            reply_markup=kb.get_domain_tags_keyboard([])
        )
    elif projects:
        await state.set_state(GoalCreation.parent)
        await callback.message.edit_text(
            uk.GOALS['create_parent'],
            reply_markup=kb.get_parent_keyboard(projects)
        )
    else:
        await state.set_state(GoalCreation.domain_tags)
        await callback.message.edit_text(
            uk.GOALS['create_tags'],
            reply_markup=kb.get_domain_tags_keyboard([])
        )
    
    await callback.answer()


@router.message(GoalCreation.deadline_custom)
async def goal_deadline_custom(message: Message, state: FSMContext):
    """Отримуємо кастомну дату дедлайну."""
    text = message.text.strip()
    
    try:
        if "." in text:
            parts = text.split(".")
            if len(parts) == 3:
                day, month, year = parts
            else:
                day, month = parts
                year = date.today().year
            deadline = date(int(year), int(month), int(day)).isoformat()
        else:
            await message.answer(uk.ERRORS['invalid_date'])
            return
    except ValueError:
        await message.answer(uk.ERRORS['invalid_date'])
        return
    
    await state.update_data(deadline=deadline)
    
    user_id = message.from_user.id
    projects = await queries.get_projects(user_id)
    data = await state.get_data()
    
    # Якщо parent_id вже обраний — пропускаємо
    if data.get('parent_id'):
        await state.set_state(GoalCreation.domain_tags)
        await message.answer(
            uk.GOALS['create_tags'],
            reply_markup=kb.get_domain_tags_keyboard([])
        )
    elif projects:
        await state.set_state(GoalCreation.parent)
        await message.answer(
            uk.GOALS['create_parent'],
            reply_markup=kb.get_parent_keyboard(projects)
        )
    else:
        await state.set_state(GoalCreation.domain_tags)
        await message.answer(
            uk.GOALS['create_tags'],
            reply_markup=kb.get_domain_tags_keyboard([])
        )


@router.callback_query(GoalCreation.parent, F.data.startswith("goal:parent:"))
async def goal_parent(callback: CallbackQuery, state: FSMContext):
    """Отримуємо батьківський проєкт."""
    parent_value = callback.data.replace("goal:parent:", "")
    
    parent_id = None if parent_value == "none" else int(parent_value)
    await state.update_data(parent_id=parent_id)
    
    await state.set_state(GoalCreation.domain_tags)
    await state.update_data(selected_tags=[])
    
    await callback.message.edit_text(
        uk.GOALS['create_tags'],
        reply_markup=kb.get_domain_tags_keyboard([])
    )
    await callback.answer()


@router.callback_query(GoalCreation.domain_tags, F.data.startswith("goal:tag:"))
async def goal_tag_toggle(callback: CallbackQuery, state: FSMContext):
    """Перемикання тегу."""
    tag = callback.data.replace("goal:tag:", "")
    data = await state.get_data()
    selected = data.get('selected_tags', [])
    
    if tag in selected:
        selected.remove(tag)
    else:
        selected.append(tag)
    
    await state.update_data(selected_tags=selected)
    await callback.message.edit_reply_markup(
        reply_markup=kb.get_domain_tags_keyboard(selected)
    )
    await callback.answer()


@router.callback_query(GoalCreation.domain_tags, F.data == "goal:tags:done")
async def goal_tags_done(callback: CallbackQuery, state: FSMContext):
    """Завершення вибору тегів і створення цілі."""
    data = await state.get_data()
    user_id = callback.from_user.id
    
    # Створюємо ціль
    goal_id = await queries.create_goal(
        user_id=user_id,
        title=data['title'],
        goal_type=data['goal_type'],
        description=data.get('description'),
        parent_id=data.get('parent_id'),
        deadline=data.get('deadline'),
        domain_tags=data.get('selected_tags', []),
        target_value=data.get('target_value'),
        unit=data.get('unit'),
        target_min=data.get('target_min'),
        target_max=data.get('target_max'),
    )
    
    await state.clear()
    
    # Форматуємо відповідь
    type_emojis = {'project': '📁', 'target': '🎯', 'metric': '📊'}
    
    parent_str = "Без батьківського"
    if data.get('parent_id'):
        parent = await queries.get_goal_by_id(data['parent_id'], user_id)
        if parent:
            parent_str = parent['title']
    
    tags_str = ", ".join(data.get('selected_tags', [])) or "—"
    
    text = uk.GOALS['create_confirm'].format(
        type_emoji=type_emojis.get(data['goal_type'], '🎯'),
        title=data['title'],
        goal_type=data['goal_type'],
        parent=parent_str,
        deadline=data.get('deadline') or 'Без дедлайну',
        tags=tags_str
    )
    
    # Inline кнопки "що далі?"
    from bot.keyboards.common import get_after_goal_created
    next_kb = get_after_goal_created(data['goal_type'], goal_id)
    
    await callback.message.edit_text(text, parse_mode="HTML", reply_markup=next_kb)
    
    # Повертаємо головне ReplyKeyboard меню
    await callback.message.answer(
        "👆 Обери наступну дію або повернись до меню:",
        reply_markup=get_main_menu()
    )
    await callback.answer("✅ Ціль створено!")


# ╔════════════════════════════════════════════════════════════════════════════╗
# ║                            CALLBACK ACTIONS                                  ║
# ╚════════════════════════════════════════════════════════════════════════════╝

@router.callback_query(F.data == "goal:add")
async def callback_goal_add(callback: CallbackQuery, state: FSMContext):
    """Додати ціль через inline."""
    await state.clear()
    await state.set_state(GoalCreation.title)
    
    await callback.message.answer(
        uk.GOALS['create_title'],
        parse_mode="HTML",
        reply_markup=get_cancel_keyboard()
    )
    await callback.answer()


@router.callback_query(F.data.startswith("goal:add:parent:"))
async def callback_goal_add_with_parent(callback: CallbackQuery, state: FSMContext):
    """Додати дочірню ціль до конкретного проєкту."""
    parent_id = int(callback.data.split(":")[-1])
    user_id = callback.from_user.id
    
    parent = await queries.get_goal_by_id(parent_id, user_id)
    parent_title = parent['title'] if parent else 'Проєкт'
    
    await state.clear()
    # Зберігаємо parent_id щоб пропустити крок вибору батьківської цілі
    await state.update_data(parent_id=parent_id)
    await state.set_state(GoalCreation.title)
    
    await callback.message.answer(
        f"📁 Батьківський проєкт: <b>{parent_title}</b>\n\n{uk.GOALS['create_title']}",
        parse_mode="HTML",
        reply_markup=get_cancel_keyboard()
    )
    await callback.answer()


@router.callback_query(F.data.startswith("goal:view:"))
async def callback_goal_view(callback: CallbackQuery):
    """Переглянути деталі цілі."""
    goal_id = int(callback.data.split(":")[-1])
    user_id = callback.from_user.id
    
    goal = await queries.get_goal_by_id(goal_id, user_id)
    
    if not goal:
        await callback.answer("❌ Ціль не знайдено", show_alert=True)
        return
    
    type_labels = {
        'project': '📁 Проєкт',
        'target': '🎯 Ціль',
        'metric': '📊 Метрика'
    }
    
    text = f"""
{type_labels.get(goal['goal_type'], '🎯')} <b>{goal['title']}</b>

📊 Прогрес: {goal.get('progress', 0)}%
📅 Дедлайн: {goal.get('deadline') or 'Без дедлайну'}
"""
    
    if goal['goal_type'] == 'target':
        current = goal.get('current_value', 0) or 0
        target = goal.get('target_value', 0) or 0
        unit = goal.get('unit', '')
        text += f"🎯 Значення: {current}/{target} {unit}\n"
    
    if goal['goal_type'] == 'metric':
        min_v = goal.get('target_min') or '?'
        max_v = goal.get('target_max') or '?'
        text += f"📊 Діапазон: {min_v}-{max_v}\n"
    
    if goal['goal_type'] == 'habit':
        freq_labels = {'daily': 'Щодня', 'weekdays': 'По буднях', 'custom': 'Обрані дні'}
        text += f"📅 Частота: {freq_labels.get(goal.get('frequency'), goal.get('frequency', '—'))}\n"
        text += f"🔥 Серія: {goal.get('current_streak', 0)} днів\n"
        text += f"🏆 Найдовша: {goal.get('longest_streak', 0)} днів\n"
    
    if goal.get('status') == 'completed':
        text += "\n⚠️ <i>Ця ціль завершена/архівована</i>\n"
    
    if goal.get('description'):
        text += f"\n📝 {goal['description']}\n"
    
    if goal.get('domain_tags'):
        text += f"🏷 Теги: {', '.join(goal['domain_tags'])}\n"
    
    await callback.message.edit_text(
        text,
        parse_mode="HTML",
        reply_markup=kb.get_goal_actions(goal_id, goal['goal_type'], goal.get('status', 'active'))
    )
    await callback.answer()


@router.callback_query(F.data == "goals:list")
async def callback_goals_list(callback: CallbackQuery):
    """Повернутись до списку цілей."""
    await cmd_goals(callback.message, user_id=callback.from_user.id)
    await callback.answer()


@router.callback_query(F.data.startswith("goal:entry:"))
async def callback_goal_entry(callback: CallbackQuery, state: FSMContext):
    """Почати додавання запису для Target/Metric."""
    goal_id = int(callback.data.split(":")[-1])
    
    await state.set_state(GoalEntry.value)
    await state.update_data(goal_id=goal_id)
    
    await callback.message.edit_text(uk.GOALS['entry_value'])
    await callback.answer()


@router.message(GoalEntry.value)
async def goal_entry_value(message: Message, state: FSMContext):
    """Отримуємо значення запису."""
    if message.text == "❌ Скасувати":
        await state.clear()
        await message.answer(uk.CANCELLED, reply_markup=get_main_menu())
        return
    
    try:
        value = float(message.text.replace(",", "."))
    except ValueError:
        await message.answer(uk.ERRORS['invalid_number'])
        return
    
    data = await state.get_data()
    user_id = message.from_user.id
    
    await queries.add_goal_entry(data['goal_id'], user_id, value)
    
    goal = await queries.get_goal_by_id(data['goal_id'], user_id)
    progress = goal.get('progress', 0) if goal else 0
    
    await state.clear()
    
    await message.answer(
        uk.GOALS['entry_added'].format(progress=progress),
        reply_markup=get_main_menu()
    )


@router.callback_query(F.data.startswith("goal:history:"))
async def callback_goal_history(callback: CallbackQuery):
    """Показати історію записів для Target/Metric."""
    goal_id = int(callback.data.split(":")[-1])
    user_id = callback.from_user.id
    
    goal = await queries.get_goal_by_id(goal_id, user_id)
    if not goal:
        await callback.answer("❌ Ціль не знайдено", show_alert=True)
        return
    
    entries = await queries.get_goal_entries(goal_id, user_id, days=90)
    
    type_emojis = {'target': '🎯', 'metric': '📊'}
    emoji = type_emojis.get(goal['goal_type'], '📌')
    
    text = f"📈 <b>Історія: {goal['title']}</b>\n\n"
    
    if not entries:
        text += "<i>Записів поки немає</i>"
    else:
        for entry in entries[:20]:  # Показуємо останні 20
            entry_date = entry.get('date', '')
            try:
                from datetime import datetime as dt
                d = dt.fromisoformat(entry_date)
                date_str = d.strftime("%d.%m")
            except Exception:
                date_str = entry_date
            
            value = entry.get('value', 0)
            unit = goal.get('unit', '')
            notes = entry.get('notes', '')
            notes_str = f" — {notes}" if notes else ""
            
            text += f"  {date_str}: <b>{value}</b> {unit}{notes_str}\n"
        
        if len(entries) > 20:
            text += f"\n<i>... та ще {len(entries) - 20} записів</i>"
        
        # Для Target: показати прогрес
        if goal['goal_type'] == 'target':
            current = goal.get('current_value', 0) or 0
            target_v = goal.get('target_value', 1) or 1
            pct = min(100, int(current / target_v * 100))
            text += f"\n\n{emoji} Прогрес: {current}/{target_v} {unit} ({pct}%)"
        
        # Для Metric: показати поточне значення та діапазон
        elif goal['goal_type'] == 'metric':
            if entries:
                latest = entries[0].get('value', 0)
                min_v = goal.get('target_min') or '?'
                max_v = goal.get('target_max') or '?'
                text += f"\n\n{emoji} Поточне: <b>{latest}</b> (діапазон: {min_v}-{max_v})"
    
    from aiogram.types import InlineKeyboardMarkup, InlineKeyboardButton
    keyboard = InlineKeyboardMarkup(inline_keyboard=[
        [
            InlineKeyboardButton(text="➕ Додати запис", callback_data=f"goal:entry:{goal_id}"),
            InlineKeyboardButton(text="◀️ Назад", callback_data=f"goal:view:{goal_id}")
        ]
    ])
    
    await callback.message.edit_text(text, parse_mode="HTML", reply_markup=keyboard)
    await callback.answer()


@router.callback_query(F.data.startswith("goal:complete:"))
async def callback_goal_complete(callback: CallbackQuery):
    """Завершити ціль."""
    goal_id = int(callback.data.split(":")[-1])
    user_id = callback.from_user.id
    
    success = await queries.complete_goal(goal_id, user_id)
    
    if success:
        await callback.answer("✅ Ціль завершено!", show_alert=True)
        await cmd_goals(callback.message, user_id=callback.from_user.id)
    else:
        await callback.answer("❌ Помилка", show_alert=True)


@router.callback_query(F.data.startswith("goal:delete:"))
async def callback_goal_delete(callback: CallbackQuery):
    """Підтвердження видалення."""
    goal_id = int(callback.data.split(":")[-1])
    
    await callback.message.edit_text(
        "🗑 <b>Видалити ціль?</b>\n\nЦю дію неможливо скасувати.",
        parse_mode="HTML",
        reply_markup=kb.get_delete_confirm(goal_id)
    )
    await callback.answer()


@router.callback_query(F.data.startswith("goal:delete_confirm:"))
async def callback_goal_delete_confirm(callback: CallbackQuery):
    """Фінальне видалення."""
    goal_id = int(callback.data.split(":")[-1])
    user_id = callback.from_user.id
    
    success = await queries.delete_goal(goal_id, user_id)
    
    if success:
        await callback.message.edit_text(uk.GOALS['deleted'])
        await callback.answer("🗑 Видалено")
    else:
        await callback.answer("❌ Помилка", show_alert=True)


@router.callback_query(F.data.startswith("goal:tasks:"))
async def callback_goal_tasks(callback: CallbackQuery):
    """Показати задачі проєкту з інтерактивними кнопками."""
    goal_id = int(callback.data.split(":")[-1])
    user_id = callback.from_user.id
    
    tasks = await queries.get_tasks_by_goal(goal_id, user_id)
    goal = await queries.get_goal_by_id(goal_id, user_id)
    
    text = f"📁 <b>{goal['title'] if goal else 'Проєкт'}</b>\n\n📋 <b>Задачі:</b>\n"
    
    if tasks:
        priority_icons = {
            0: "🔴", 1: "🟠", 2: "🟡", 3: "🟢",
            'urgent': "🔴", 'high': "🟠", 'medium': "🟡", 'low': "🟢"
        }
        for task in tasks:
            status = "✅" if task['is_completed'] else "⬜"
            p = priority_icons.get(task.get('priority', 2), '🟡')
            text += f"  {status} {p} [{task['id']}] {task['title']}\n"
        
        done = sum(1 for t in tasks if t['is_completed'])
        text += f"\n📊 Виконано: {done}/{len(tasks)}"
    else:
        text += "  <i>Задач поки немає</i>"
    
    # Клавіатура з задачами + дії
    from aiogram.utils.keyboard import InlineKeyboardBuilder
    from aiogram.types import InlineKeyboardButton
    builder = InlineKeyboardBuilder()
    
    if tasks:
        for task in tasks:
            status = "✅" if task['is_completed'] else "⬜"
            builder.button(
                text=f"{status} {task['title'][:30]}",
                callback_data=f"task:view:{task['id']}"
            )
    
    builder.adjust(1)
    
    # Дії
    builder.row(
        InlineKeyboardButton(text="➕ Додати задачу", callback_data=f"task:add:goal:{goal_id}"),
        InlineKeyboardButton(text="◀️ До проєкту", callback_data=f"goal:view:{goal_id}")
    )
    
    await callback.message.edit_text(text, parse_mode="HTML", reply_markup=builder.as_markup())
    await callback.answer()


@router.callback_query(F.data.startswith("goal:children:"))
async def callback_goal_children(callback: CallbackQuery):
    """Показати дочірні цілі проєкту з інтерактивними кнопками."""
    goal_id = int(callback.data.split(":")[-1])
    user_id = callback.from_user.id
    
    children = await queries.get_child_goals(goal_id, user_id)
    goal = await queries.get_goal_by_id(goal_id, user_id)
    
    type_emojis = {'project': '📁', 'habit': '✅', 'target': '🎯', 'metric': '📊'}
    
    text = f"📁 <b>{goal['title'] if goal else 'Проєкт'}</b>\n\n🎯 <b>Дочірні цілі:</b>\n"
    
    if children:
        for child in children:
            emoji = type_emojis.get(child['goal_type'], '🎯')
            progress = child.get('progress', 0)
            status = "✅" if child.get('status') == 'completed' else emoji
            text += f"  {status} [{child['id']}] {child['title']} — {progress}%\n"
    else:
        text += "  <i>Дочірніх цілей поки немає</i>"
    
    # Клавіатура з цілями + дії
    from aiogram.utils.keyboard import InlineKeyboardBuilder
    from aiogram.types import InlineKeyboardButton
    builder = InlineKeyboardBuilder()
    
    if children:
        for child in children:
            emoji = type_emojis.get(child['goal_type'], '🎯')
            progress = child.get('progress', 0)
            builder.button(
                text=f"{emoji} {child['title'][:25]} [{progress}%]",
                callback_data=f"goal:view:{child['id']}"
            )
    
    builder.adjust(1)
    
    # Дії
    builder.row(
        InlineKeyboardButton(text="➕ Додати ціль", callback_data=f"goal:add:parent:{goal_id}"),
        InlineKeyboardButton(text="◀️ До проєкту", callback_data=f"goal:view:{goal_id}")
    )
    
    await callback.message.edit_text(text, parse_mode="HTML", reply_markup=builder.as_markup())
    await callback.answer()


@router.callback_query(F.data.startswith("goals:header:"))
async def callback_goals_header(callback: CallbackQuery):
    """Ігноруємо кліки на заголовки."""
    await callback.answer()


@router.callback_query(F.data == "goal:cancel")
async def callback_goal_cancel(callback: CallbackQuery, state: FSMContext):
    """Скасування створення цілі."""
    await state.clear()
    await callback.message.edit_text(uk.CANCELLED)
    await callback.answer()


# ═══════════════════════════════════════════════════════════════════════════════
#                         FILTER HANDLERS
# ═══════════════════════════════════════════════════════════════════════════════

@router.callback_query(F.data.startswith("goals:filter:"))
async def callback_goals_filter(callback: CallbackQuery, state: FSMContext) -> None:
    """
    Фільтрувати список цілей.
    Callback: goals:filter:{filter_type}
    """
    filter_type = callback.data.split(":")[2]  # active, completed, all
    user_id = callback.from_user.id

    async with aiosqlite.connect(DATABASE_PATH) as db:
        if filter_type == "active":
            goals = await get_all_goals_direct(db, user_id=user_id, is_completed=False)
        elif filter_type == "completed":
            goals = await get_all_goals_direct(db, user_id=user_id, is_completed=True)
        else:  # all
            goals = await get_all_goals_direct(db, user_id=user_id, is_completed=None)

    locale = get_locale('uk')

    # Формуємо текст
    if not goals:
        text = locale.GOALS['empty']
    else:
        text = locale.GOALS['title_all'] + "\n\n"

        # Групуємо по типах
        by_type = {}
        for goal in goals:
            goal_type = goal.get('goal_type', 'project')
            if goal_type not in by_type:
                by_type[goal_type] = []
            by_type[goal_type].append(goal)

        type_emojis = {
            'project': '📁',
            'habit': '✅',
            'target': '🎯',
            'metric': '📊',
        }

        for goal_type, type_goals in by_type.items():
            emoji = type_emojis.get(goal_type, '📌')
            text += f"\n<b>{emoji} {locale.GOALS.get(f'type_{goal_type}', goal_type)}</b>\n"
            for goal in type_goals:
                status = "✅" if goal.get('is_completed') else "📋"
                progress = goal.get('progress', 0)
                text += f"{status} {goal['title']} ({progress}%)\n"

    # Клавіатура фільтрів
    keyboard = get_goals_filter_keyboard(current_filter=filter_type)

    await callback.message.edit_text(text, reply_markup=keyboard, parse_mode="HTML")
    await callback.answer()


# ═══════════════════════════════════════════════════════════════════════════════
#                         EDIT HANDLERS FOR GOALS
# ═══════════════════════════════════════════════════════════════════════════════

@router.callback_query(F.data.startswith("goal:edit:"))
async def callback_goal_edit(callback: CallbackQuery, state: FSMContext) -> None:
    """
    Відкрити меню редагування цілі.
    Callback: goal:edit:{goal_id}
    """
    await state.clear()

    goal_id = int(callback.data.split(":")[2])

    async with aiosqlite.connect(DATABASE_PATH) as db:
        goal = await get_goal_by_id_direct(db, goal_id)

    if not goal:
        await callback.answer("❌ Ціль не знайдено", show_alert=True)
        return

    await state.update_data(edit_goal_id=goal_id, goal_type=goal.get('goal_type', 'project'))

    locale = get_locale('uk')

    type_emojis = {'project': '📁', 'habit': '✅', 'target': '🎯', 'metric': '📊'}
    emoji = type_emojis.get(goal.get('goal_type'), '📌')

    text = locale.GOALS['edit_title'].format(emoji=emoji, title=goal['title'])
    text += locale.GOALS['edit_select_field']

    keyboard = get_goal_edit_keyboard(goal_id, goal.get('goal_type', 'project'))

    await callback.message.edit_text(text, reply_markup=keyboard, parse_mode="HTML")
    await callback.answer()


@router.callback_query(F.data.startswith("goal:edit_field:"))
async def callback_goal_edit_field(callback: CallbackQuery, state: FSMContext) -> None:
    """
    Обробка вибору поля для редагування.
    Callback: goal:edit_field:{goal_id}:{field}
    """
    parts = callback.data.split(":")
    goal_id = int(parts[2])
    field = parts[3]

    locale = get_locale('uk')

    await state.update_data(edit_goal_id=goal_id, edit_field=field)

    if field == "title":
        await state.set_state(GoalEdit.new_title)
        await callback.message.edit_text(locale.GOALS['edit_new_title'], parse_mode="HTML")

    elif field == "description":
        await state.set_state(GoalEdit.new_description)
        await callback.message.edit_text(locale.GOALS['edit_new_description'], parse_mode="HTML")

    elif field == "deadline":
        keyboard = get_deadline_goal_keyboard(goal_id)
        await callback.message.edit_text(
            locale.GOALS['edit_new_deadline'],
            reply_markup=keyboard,
            parse_mode="HTML"
        )

    elif field == "target_value":
        await state.set_state(GoalEdit.new_target_value)
        await callback.message.edit_text(locale.GOALS['edit_new_target'], parse_mode="HTML")

    elif field == "range":
        await state.set_state(GoalEdit.new_range)
        await callback.message.edit_text(locale.GOALS['edit_new_range'], parse_mode="HTML")

    elif field == "unit":
        await state.set_state(GoalEdit.new_unit)
        await callback.message.edit_text(locale.GOALS['edit_new_unit'], parse_mode="HTML")

    elif field == "tags":
        async with aiosqlite.connect(DATABASE_PATH) as db:
            goal = await get_goal_by_id_direct(db, goal_id)

        current_tags = goal.get('domain_tags', '').split(',') if goal.get('domain_tags') else []
        current_tags = [t.strip() for t in current_tags if t.strip()]

        await state.update_data(selected_tags=current_tags)

        keyboard = get_tags_edit_keyboard(goal_id, current_tags)
        await callback.message.edit_text(
            "🏷 Оберіть теги:",
            reply_markup=keyboard,
            parse_mode="HTML"
        )

    await callback.answer()


@router.callback_query(F.data.startswith("goal:set_deadline:"))
async def callback_goal_set_deadline(callback: CallbackQuery, state: FSMContext) -> None:
    """
    Встановити новий дедлайн для цілі.
    Callback: goal:set_deadline:{goal_id}:{deadline_type}
    """
    parts = callback.data.split(":")
    goal_id = int(parts[2])
    deadline_type = parts[3]

    locale = get_locale('uk')

    if deadline_type == "custom":
        await state.update_data(edit_goal_id=goal_id)
        await state.set_state(GoalEdit.new_deadline)
        await callback.message.edit_text(locale.GOALS['edit_new_deadline'], parse_mode="HTML")
        await callback.answer()
        return

    today = datetime.now().date()

    if deadline_type == "week":
        days_until_sunday = 6 - today.weekday()
        new_deadline = today + timedelta(days=days_until_sunday)
    elif deadline_type == "month":
        if today.month == 12:
            new_deadline = today.replace(year=today.year + 1, month=1, day=1) - timedelta(days=1)
        else:
            new_deadline = today.replace(month=today.month + 1, day=1) - timedelta(days=1)
    elif deadline_type == "quarter":
        quarter_end_month = ((today.month - 1) // 3 + 1) * 3
        if quarter_end_month > 12:
            new_deadline = datetime(today.year + 1, 3, 31).date()
        else:
            if quarter_end_month in [1, 3, 5, 7, 8, 10, 12]:
                last_day = 31
            elif quarter_end_month in [4, 6, 9, 11]:
                last_day = 30
            else:
                last_day = 28
            new_deadline = datetime(today.year, quarter_end_month, last_day).date()
    elif deadline_type == "year":
        new_deadline = datetime(today.year, 12, 31).date()
    elif deadline_type == "none":
        new_deadline = None
    else:
        new_deadline = None

    async with aiosqlite.connect(DATABASE_PATH) as db:
        deadline_str = new_deadline.isoformat() if new_deadline else None
        await update_goal_direct(db, goal_id, deadline=deadline_str)
        goal = await get_goal_by_id_direct(db, goal_id)

    await callback.answer(locale.GOALS['edit_saved'], show_alert=False)
    await _show_goal_view(callback.message, goal, locale)
    await state.clear()


@router.callback_query(F.data.startswith("goal:toggle_tag:"))
async def callback_goal_toggle_tag(callback: CallbackQuery, state: FSMContext) -> None:
    """
    Перемкнути тег.
    Callback: goal:toggle_tag:{goal_id}:{tag}
    """
    parts = callback.data.split(":")
    goal_id = int(parts[2])
    tag = parts[3]

    data = await state.get_data()
    selected_tags = data.get('selected_tags', [])

    if tag in selected_tags:
        selected_tags.remove(tag)
    else:
        selected_tags.append(tag)

    await state.update_data(selected_tags=selected_tags)

    keyboard = get_tags_edit_keyboard(goal_id, selected_tags)
    await callback.message.edit_reply_markup(reply_markup=keyboard)
    await callback.answer()


@router.callback_query(F.data.startswith("goal:save_tags:"))
async def callback_goal_save_tags(callback: CallbackQuery, state: FSMContext) -> None:
    """
    Зберегти теги.
    Callback: goal:save_tags:{goal_id}
    """
    goal_id = int(callback.data.split(":")[2])

    data = await state.get_data()
    selected_tags = data.get('selected_tags', [])
    tags_str = ','.join(selected_tags) if selected_tags else None

    async with aiosqlite.connect(DATABASE_PATH) as db:
        await update_goal_direct(db, goal_id, domain_tags=tags_str)
        goal = await get_goal_by_id_direct(db, goal_id)

    locale = get_locale('uk')
    await callback.answer(locale.GOALS['edit_saved'], show_alert=False)
    await _show_goal_view(callback.message, goal, locale)
    await state.clear()


@router.callback_query(F.data.startswith("goal:restore:"))
async def callback_goal_restore(callback: CallbackQuery) -> None:
    """
    Відновити завершену ціль.
    Callback: goal:restore:{goal_id}
    """
    goal_id = int(callback.data.split(":")[2])
    user_id = callback.from_user.id

    # Використовуємо restore_goal який правильно ставить status='active'
    success = await queries.restore_goal(goal_id, user_id)
    
    if success:
        goal = await queries.get_goal_by_id(goal_id, user_id)
        
        # Перерахувати прогрес батьківського проєкту
        if goal and goal.get('parent_id'):
            await queries.recalculate_project_progress(goal['parent_id'], user_id)
        
        await callback.answer("✅ Ціль відновлено!", show_alert=True)
        
        # Повертаємо до списку цілей (або звичок)
        if goal and goal.get('goal_type') == 'habit':
            from bot.handlers.habits import cmd_habits
            await cmd_habits(callback.message, user_id=user_id)
        else:
            await cmd_goals(callback.message, user_id=user_id)
    else:
        await callback.answer("❌ Помилка відновлення", show_alert=True)


# ═══════════════════════════════════════════════════════════════════════════════
#                         MESSAGE HANDLERS (FSM) — GOALS
# ═══════════════════════════════════════════════════════════════════════════════

@router.message(GoalEdit.new_title)
async def goal_edit_new_title(message: Message, state: FSMContext) -> None:
    """Обробка введення нової назви цілі."""
    locale = get_locale('uk')
    data = await state.get_data()
    goal_id = data.get('edit_goal_id')

    if not goal_id:
        await message.answer(locale.ERRORS['general'])
        await state.clear()
        return

    new_title = message.text.strip()

    if not new_title:
        await message.answer(locale.ERRORS['empty_title'])
        return

    async with aiosqlite.connect(DATABASE_PATH) as db:
        await update_goal_direct(db, goal_id, title=new_title)
        goal = await get_goal_by_id_direct(db, goal_id)

    await message.answer(locale.GOALS['edit_saved'])
    await _show_goal_view_message(message, goal, locale)
    await state.clear()


@router.message(GoalEdit.new_description)
async def goal_edit_new_description(message: Message, state: FSMContext) -> None:
    """Обробка введення нового опису."""
    locale = get_locale('uk')
    data = await state.get_data()
    goal_id = data.get('edit_goal_id')

    if not goal_id:
        await message.answer(locale.ERRORS['general'])
        await state.clear()
        return

    new_description = message.text.strip()
    if new_description == '-':
        new_description = None

    async with aiosqlite.connect(DATABASE_PATH) as db:
        await update_goal_direct(db, goal_id, description=new_description)
        goal = await get_goal_by_id_direct(db, goal_id)

    await message.answer(locale.GOALS['edit_saved'])
    await _show_goal_view_message(message, goal, locale)
    await state.clear()


@router.message(GoalEdit.new_deadline)
async def goal_edit_new_deadline(message: Message, state: FSMContext) -> None:
    """Обробка введення нового дедлайну."""
    locale = get_locale('uk')
    data = await state.get_data()
    goal_id = data.get('edit_goal_id')

    if not goal_id:
        await message.answer(locale.ERRORS['general'])
        await state.clear()
        return

    text = message.text.strip()

    match = DATE_PATTERN.match(text)
    if not match:
        await message.answer(locale.ERRORS['invalid_date'])
        return

    day = int(match.group(1))
    month = int(match.group(2))
    year = int(match.group(3)) if match.group(3) else datetime.now().year

    try:
        new_date = datetime(year, month, day).date()
    except ValueError:
        await message.answer(locale.ERRORS['invalid_date'])
        return

    async with aiosqlite.connect(DATABASE_PATH) as db:
        await update_goal_direct(db, goal_id, deadline=new_date.isoformat())
        goal = await get_goal_by_id_direct(db, goal_id)

    await message.answer(locale.GOALS['edit_saved'])
    await _show_goal_view_message(message, goal, locale)
    await state.clear()


@router.message(GoalEdit.new_target_value)
async def goal_edit_new_target(message: Message, state: FSMContext) -> None:
    """Обробка введення нового цільового значення."""
    locale = get_locale('uk')
    data = await state.get_data()
    goal_id = data.get('edit_goal_id')

    if not goal_id:
        await message.answer(locale.ERRORS['general'])
        await state.clear()
        return

    try:
        new_target = float(message.text.strip())
    except ValueError:
        await message.answer(locale.ERRORS['invalid_number'])
        return

    async with aiosqlite.connect(DATABASE_PATH) as db:
        await update_goal_direct(db, goal_id, target_value=new_target)
        goal = await get_goal_by_id_direct(db, goal_id)

    await message.answer(locale.GOALS['edit_saved'])
    await _show_goal_view_message(message, goal, locale)
    await state.clear()


@router.message(GoalEdit.new_range)
async def goal_edit_new_range(message: Message, state: FSMContext) -> None:
    """Обробка введення нового діапазону (для metric)."""
    locale = get_locale('uk')
    data = await state.get_data()
    goal_id = data.get('edit_goal_id')

    if not goal_id:
        await message.answer(locale.ERRORS['general'])
        await state.clear()
        return

    text = message.text.strip()
    match = RANGE_PATTERN.match(text)

    if not match:
        await message.answer(locale.ERRORS['invalid_range'])
        return

    target_min = float(match.group(1))
    target_max = float(match.group(2))

    if target_min >= target_max:
        await message.answer(locale.ERRORS['invalid_range'])
        return

    async with aiosqlite.connect(DATABASE_PATH) as db:
        await update_goal_direct(db, goal_id, target_min=target_min, target_max=target_max)
        goal = await get_goal_by_id_direct(db, goal_id)

    await message.answer(locale.GOALS['edit_saved'])
    await _show_goal_view_message(message, goal, locale)
    await state.clear()


@router.message(GoalEdit.new_unit)
async def goal_edit_new_unit(message: Message, state: FSMContext) -> None:
    """Обробка введення нової одиниці виміру."""
    locale = get_locale('uk')
    data = await state.get_data()
    goal_id = data.get('edit_goal_id')

    if not goal_id:
        await message.answer(locale.ERRORS['general'])
        await state.clear()
        return

    new_unit = message.text.strip()
    if new_unit == '-':
        new_unit = None

    async with aiosqlite.connect(DATABASE_PATH) as db:
        await update_goal_direct(db, goal_id, unit=new_unit)
        goal = await get_goal_by_id_direct(db, goal_id)

    await message.answer(locale.GOALS['edit_saved'])
    await _show_goal_view_message(message, goal, locale)
    await state.clear()


# ═══════════════════════════════════════════════════════════════════════════════
#                         HELPER FUNCTIONS — GOALS
# ═══════════════════════════════════════════════════════════════════════════════

async def _show_goal_view(message, goal: dict, locale) -> None:
    """Показати перегляд цілі (edit_text версія)."""
    text = _format_goal_view(goal, locale)
    keyboard = get_goal_view_keyboard(
        goal['id'],
        goal.get('goal_type', 'project'),
        is_completed=goal.get('is_completed', False)
    )
    await message.edit_text(text, reply_markup=keyboard, parse_mode="HTML")


async def _show_goal_view_message(message: Message, goal: dict, locale) -> None:
    """Показати перегляд цілі (нове повідомлення)."""
    text = _format_goal_view(goal, locale)
    keyboard = get_goal_view_keyboard(
        goal['id'],
        goal.get('goal_type', 'project'),
        is_completed=goal.get('is_completed', False)
    )
    await message.answer(text, reply_markup=keyboard, parse_mode="HTML")


def _format_goal_view(goal: dict, locale) -> str:
    """Форматувати текст перегляду цілі."""
    type_emojis = {'project': '📁', 'habit': '✅', 'target': '🎯', 'metric': '📊'}
    emoji = type_emojis.get(goal.get('goal_type'), '📌')

    lines = [locale.GOALS['view_title'].format(emoji=emoji, title=goal['title']), ""]

    if goal.get('description'):
        lines.append(locale.GOALS['view_description'].format(description=goal['description']))

    lines.append(locale.GOALS['view_progress'].format(progress=goal.get('progress', 0)))

    deadline = goal.get('deadline')
    if deadline:
        try:
            deadline_str = datetime.fromisoformat(deadline).strftime("%d.%m.%Y")
        except:
            deadline_str = deadline
        lines.append(locale.GOALS['view_deadline'].format(deadline=deadline_str))

    goal_type = goal.get('goal_type')
    if goal_type == 'target':
        current = goal.get('current_value', 0)
        target = goal.get('target_value', 0)
        unit = goal.get('unit', '')
        lines.append(locale.GOALS['view_target'].format(current=current, target=target, unit=unit))
    elif goal_type == 'metric':
        min_val = goal.get('target_min', 0)
        max_val = goal.get('target_max', 0)
        unit = goal.get('unit', '')
        lines.append(locale.GOALS['view_range'].format(min=min_val, max=max_val, unit=unit))

    tags = goal.get('domain_tags')
    if tags:
        lines.append(locale.GOALS['view_tags'].format(tags=tags))

    return "\n".join(lines)
