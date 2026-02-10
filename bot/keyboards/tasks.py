"""
Inline клавіатури для задач.
LifeHub Bot v4.0
"""

from aiogram.types import InlineKeyboardMarkup, InlineKeyboardButton
from aiogram.utils.keyboard import InlineKeyboardBuilder
from typing import List, Dict, Any


def get_task_actions(task_id: int, is_completed: bool = False) -> InlineKeyboardMarkup:
    """Дії для задачі."""
    builder = InlineKeyboardBuilder()
    
    if not is_completed:
        builder.button(text="✅ Виконати", callback_data=f"task:done:{task_id}")
    else:
        builder.button(text="↩️ Повернути", callback_data=f"task:undone:{task_id}")
    
    builder.button(text="✏️", callback_data=f"task:edit:{task_id}")
    builder.button(text="🗑", callback_data=f"task:delete:{task_id}")
    
    builder.adjust(1, 2)
    return builder.as_markup()


def get_tasks_list(tasks: List[Dict[str, Any]], page: int = 0, per_page: int = 5) -> InlineKeyboardMarkup:
    """Список задач з пагінацією."""
    builder = InlineKeyboardBuilder()
    
    # Визначаємо діапазон
    start = page * per_page
    end = start + per_page
    page_tasks = tasks[start:end]
    
    # Кнопки задач
    for task in page_tasks:
        status = "✅" if task.get('is_completed') else ("🔄" if task.get('is_recurring') else "⬜")
        priority_icons = {
            0: "🔴", 1: "🟠", 2: "🟡", 3: "🟢",
            'urgent': "🔴", 'high': "🟠", 'medium': "🟡", 'low': "🟢"
        }
        priority = priority_icons.get(task.get('priority', 2), '🟡')
        
        text = f"{status} {priority} {task['title'][:30]}"
        builder.button(text=text, callback_data=f"task:view:{task['id']}")
    
    builder.adjust(1)
    
    # Пагінація
    pagination = []
    total_pages = (len(tasks) + per_page - 1) // per_page
    
    if page > 0:
        pagination.append(
            InlineKeyboardButton(text="◀️", callback_data=f"tasks:page:{page-1}")
        )
    
    pagination.append(
        InlineKeyboardButton(text=f"{page+1}/{total_pages}", callback_data="tasks:page:current")
    )
    
    if page < total_pages - 1:
        pagination.append(
            InlineKeyboardButton(text="▶️", callback_data=f"tasks:page:{page+1}")
        )
    
    if total_pages > 1:
        builder.row(*pagination)
    
    # Кнопка додавання
    builder.row(InlineKeyboardButton(text="➕ Додати задачу", callback_data="task:add"))
    
    return builder.as_markup()


def get_priority_keyboard() -> InlineKeyboardMarkup:
    """Вибір пріоритету."""
    builder = InlineKeyboardBuilder()
    
    builder.button(text="🔴 Терміново", callback_data="task:priority:0")
    builder.button(text="🟠 Високий", callback_data="task:priority:1")
    builder.button(text="🟡 Середній", callback_data="task:priority:2")
    builder.button(text="🟢 Низький", callback_data="task:priority:3")
    
    builder.adjust(2)
    return builder.as_markup()


def get_deadline_keyboard() -> InlineKeyboardMarkup:
    """Вибір дедлайну."""
    builder = InlineKeyboardBuilder()
    
    builder.button(text="📅 Сьогодні", callback_data="task:deadline:today")
    builder.button(text="📅 Завтра", callback_data="task:deadline:tomorrow")
    builder.button(text="📅 Цей тиждень", callback_data="task:deadline:week")
    builder.button(text="📅 Без дедлайну", callback_data="task:deadline:none")
    builder.button(text="📅 Ввести дату", callback_data="task:deadline:custom")
    builder.button(text="❌ Скасувати", callback_data="task:cancel")
    
    builder.adjust(2, 2, 2)
    return builder.as_markup()


def get_time_keyboard() -> InlineKeyboardMarkup:
    """Вибір часу."""
    builder = InlineKeyboardBuilder()
    
    builder.button(text="🌅 09:00", callback_data="task:time:09:00")
    builder.button(text="☀️ 14:00", callback_data="task:time:14:00")
    builder.button(text="🌆 18:00", callback_data="task:time:18:00")
    builder.button(text="⏰ Ввести час", callback_data="task:time:custom")
    builder.button(text="⏭ Без часу", callback_data="task:time:none")
    
    builder.adjust(3, 2)
    return builder.as_markup()


def get_goal_keyboard(projects: List[Dict[str, Any]]) -> InlineKeyboardMarkup:
    """Вибір проєкту для прив'язки."""
    builder = InlineKeyboardBuilder()
    
    for project in projects[:10]:
        builder.button(
            text=f"📁 {project['title'][:25]}",
            callback_data=f"task:goal:{project['id']}"
        )
    
    builder.button(text="⏭ Без проєкту", callback_data="task:goal:none")
    
    builder.adjust(1)
    return builder.as_markup()


def get_recurring_keyboard() -> InlineKeyboardMarkup:
    """Вибір типу повторення."""
    builder = InlineKeyboardBuilder()
    
    builder.button(text="📅 Щодня", callback_data="task:recurring:daily")
    builder.button(text="📅 По буднях", callback_data="task:recurring:weekdays")
    builder.button(text="📅 Обрати дні", callback_data="task:recurring:custom")
    builder.button(text="⏭ Не повторювати", callback_data="task:recurring:none")
    
    builder.adjust(2, 2)
    return builder.as_markup()


def get_weekdays_inline(selected: List[int] = None) -> InlineKeyboardMarkup:
    """Inline вибір днів тижня."""
    selected = selected or []
    builder = InlineKeyboardBuilder()
    
    days = [
        ("Пн", 1), ("Вт", 2), ("Ср", 3), ("Чт", 4),
        ("Пт", 5), ("Сб", 6), ("Нд", 7)
    ]
    
    for name, num in days:
        mark = "✅" if num in selected else "⬜"
        builder.button(text=f"{mark} {name}", callback_data=f"task:day:{num}")
    
    builder.button(text="✅ Готово", callback_data="task:days:done")
    
    builder.adjust(4, 3, 1)
    return builder.as_markup()


def get_delete_confirm(task_id: int) -> InlineKeyboardMarkup:
    """Підтвердження видалення."""
    builder = InlineKeyboardBuilder()
    
    builder.button(text="✅ Так, видалити", callback_data=f"task:delete_confirm:{task_id}")
    builder.button(text="❌ Скасувати", callback_data=f"task:view:{task_id}")
    
    builder.adjust(2)
    return builder.as_markup()


# ═══════════════════════════════════════════════════════════════════════════════
#                         EDIT KEYBOARDS FOR TASKS
# ═══════════════════════════════════════════════════════════════════════════════

def get_task_edit_keyboard(task_id: int, is_recurring: bool = False) -> InlineKeyboardMarkup:
    """
    Клавіатура для вибору поля редагування задачі.

    Args:
        task_id: ID задачі
        is_recurring: Чи це повторювана задача

    Returns:
        InlineKeyboardMarkup з полями для редагування
    """
    buttons = [      # Рядок 1: Назва та Пріоритет
        [
            InlineKeyboardButton(
                text="📝 Назва",
                callback_data=f"task:edit_field:{task_id}:title"
            ),
            InlineKeyboardButton(
                text="🎯 Пріоритет",
                callback_data=f"task:edit_field:{task_id}:priority"
            ),
        ],
        # Рядок 2: Дедлайн та Час
        [
            InlineKeyboardButton(
                text="📅 Дедлайн",
                callback_data=f"task:edit_field:{task_id}:deadline"
            ),
            InlineKeyboardButton(
                text="⏰ Час",
                callback_data=f"task:edit_field:{task_id}:time"
            ),
        ],
        # Рядок 3: Проєкт
        [
            InlineKeyboardButton(
                text="📁 Проєкт",
                callback_data=f"task:edit_field:{task_id}:goal"
            ),
        ]
    ]
    # Рядок 4: Назад
    buttons.append([
        InlineKeyboardButton(
            text="◀️ Назад",
            callback_data=f"task:view:{task_id}"
        ),
    ])

    return InlineKeyboardMarkup(inline_keyboard=buttons)


def get_priority_edit_keyboard(task_id: int) -> InlineKeyboardMarkup:
    """
    Клавіатура для вибору нового пріоритету.

    Args:
        task_id: ID задачі

    Returns:
        InlineKeyboardMarkup з варіантами пріоритетів
    """
    buttons = [
        [
            InlineKeyboardButton(
                text="🔴 Терміново",
                callback_data=f"task:set_priority:{task_id}:urgent"
            ),
        ],
        [
            InlineKeyboardButton(
                text="🟠 Високий",
                callback_data=f"task:set_priority:{task_id}:high"
            ),
        ],
        [
            InlineKeyboardButton(
                text="🟡 Середній",
                callback_data=f"task:set_priority:{task_id}:medium"
            ),
        ],
        [
            InlineKeyboardButton(
                text="🟢 Низький",
                callback_data=f"task:set_priority:{task_id}:low"
            ),
        ],
        [
            InlineKeyboardButton(
                text="⚪ Без пріоритету",
                callback_data=f"task:set_priority:{task_id}:none"
            ),
        ],
        [
            InlineKeyboardButton(
                text="◀️ Назад",
                callback_data=f"task:edit:{task_id}"
            ),
        ],
    ]

    return InlineKeyboardMarkup(inline_keyboard=buttons)


def get_deadline_edit_keyboard(task_id: int) -> InlineKeyboardMarkup:
    """
    Клавіатура для вибору нового дедлайну.

    Args:
        task_id: ID задачі

    Returns:
        InlineKeyboardMarkup з варіантами дедлайнів
    """
    buttons = [
        [
            InlineKeyboardButton(
                text="📅 Сьогодні",
                callback_data=f"task:set_deadline:{task_id}:today"
            ),
            InlineKeyboardButton(
                text="📅 Завтра",
                callback_data=f"task:set_deadline:{task_id}:tomorrow"
            ),
        ],
        [
            InlineKeyboardButton(
                text="📅 Цей тиждень",
                callback_data=f"task:set_deadline:{task_id}:week"
            ),
            InlineKeyboardButton(
                text="📅 Цей місяць",
                callback_data=f"task:set_deadline:{task_id}:month"
            ),
        ],
        [
            InlineKeyboardButton(
                text="📅 Ввести дату",
                callback_data=f"task:set_deadline:{task_id}:custom"
            ),
        ],
        [
            InlineKeyboardButton(
                text="⏭ Без дедлайну",
                callback_data=f"task:set_deadline:{task_id}:none"
            ),
        ],
        [
            InlineKeyboardButton(
                text="◀️ Назад",
                callback_data=f"task:edit:{task_id}"
            ),
        ],
    ]

    return InlineKeyboardMarkup(inline_keyboard=buttons)


def get_time_edit_keyboard(task_id: int) -> InlineKeyboardMarkup:
    """
    Клавіатура для вибору нового часу.

    Args:
        task_id: ID задачі

    Returns:
        InlineKeyboardMarkup з варіантами часу
    """
    buttons = [
        [
            InlineKeyboardButton(
                text="🌅 08:00",
                callback_data=f"task:set_time:{task_id}:08:00"
            ),
            InlineKeyboardButton(
                text="☀️ 12:00",
                callback_data=f"task:set_time:{task_id}:12:00"
            ),
        ],
        [
            InlineKeyboardButton(
                text="🌆 18:00",
                callback_data=f"task:set_time:{task_id}:18:00"
            ),
            InlineKeyboardButton(
                text="🌙 21:00",
                callback_data=f"task:set_time:{task_id}:21:00"
            ),
        ],
        [
            InlineKeyboardButton(
                text="⏰ Ввести час",
                callback_data=f"task:set_time:{task_id}:custom"
            ),
        ],
        [
            InlineKeyboardButton(
                text="⏭ Без часу",
                callback_data=f"task:set_time:{task_id}:none"
            ),
        ],
        [
            InlineKeyboardButton(
                text="◀️ Назад",
                callback_data=f"task:edit:{task_id}"
            ),
        ],
    ]

    return InlineKeyboardMarkup(inline_keyboard=buttons)


def get_goal_select_keyboard(task_id: int, projects: list) -> InlineKeyboardMarkup:
    """
    Клавіатура для вибору проєкту (цілі типу project).

    Args:
        task_id: ID задачі
        projects: Список проєктів [{'id': int, 'title': str}, ...]

    Returns:
        InlineKeyboardMarkup зі списком проєктів
    """
    buttons = []

    # Додаємо проєкти (максимум 8 для зручності)
    for project in projects[:8]:
        buttons.append([
            InlineKeyboardButton(
                text=f"📁 {project['title'][:30]}",
                callback_data=f"task:set_goal:{task_id}:{project['id']}"
            ),
        ])

    # Кнопка "Без проєкту"
    buttons.append([
        InlineKeyboardButton(
            text="⏭ Без проєкту",
            callback_data=f"task:set_goal:{task_id}:none"
        ),
    ])

    # Кнопка "Назад"
    buttons.append([
        InlineKeyboardButton(
            text="◀️ Назад",
            callback_data=f"task:edit:{task_id}"
        ),
    ])

    return InlineKeyboardMarkup(inline_keyboard=buttons)


def get_task_view_keyboard(task_id: int, is_done: bool = False) -> InlineKeyboardMarkup:
    """
    Оновлена клавіатура перегляду задачі з кнопкою Edit.

    Args:
        task_id: ID задачі
        is_done: Чи виконана задача

    Returns:
        InlineKeyboardMarkup для перегляду задачі
    """
    buttons = []

    if not is_done:
        # Рядок 1: Виконано та Редагувати
        buttons.append([
            InlineKeyboardButton(
                text="✅ Виконано",
                callback_data=f"task:done:{task_id}"
            ),
            InlineKeyboardButton(
                text="✏️ Редагувати",
                callback_data=f"task:edit:{task_id}"
            ),
        ])
    else:
        # Якщо виконана — тільки Редагувати
        buttons.append([
            InlineKeyboardButton(
                text="✏️ Редагувати",
                callback_data=f"task:edit:{task_id}"
            ),
        ])

    # Рядок 2: Видалити та Назад
    buttons.append([
        InlineKeyboardButton(
            text="🗑 Видалити",
            callback_data=f"task:delete:{task_id}"
        ),
        InlineKeyboardButton(
            text="◀️ Назад",
            callback_data="tasks:list"
        ),
    ])

    return InlineKeyboardMarkup(inline_keyboard=buttons)
