"""
Inline клавіатури для звичок.
LifeHub Bot v4.0
"""

from aiogram.types import InlineKeyboardMarkup, InlineKeyboardButton
from aiogram.utils.keyboard import InlineKeyboardBuilder
from typing import List, Dict, Any


def get_habits_today(habits: List[Dict[str, Any]]) -> InlineKeyboardMarkup:
    """Список звичок на сьогодні з швидкими діями."""
    builder = InlineKeyboardBuilder()
    
    for habit in habits:
        # Визначаємо статус
        today_status = habit.get('today_status')
        if today_status == 'done':
            status = "✅"
        elif today_status == 'skipped':
            status = "⏭"
        else:
            status = "⬜"
        
        streak = habit.get('current_streak', 0)
        streak_text = f" 🔥{streak}" if streak > 0 else ""
        
        # Час якщо є
        time_text = ""
        if habit.get('reminder_time'):
            time_text = f" {habit['reminder_time']}"
        
        builder.button(
            text=f"{status}{time_text} {habit['title'][:20]}{streak_text}",
            callback_data=f"habit:view:{habit['id']}"
        )
    
    builder.adjust(1)
    
    # Кнопки дій
    builder.row(
        InlineKeyboardButton(text="✅ Всі виконані", callback_data="habit:all_done"),
        InlineKeyboardButton(text="➕ Додати", callback_data="habit:add")
    )
    
    return builder.as_markup()


def get_habit_quick_actions(habit_id: int, is_done: bool = False) -> InlineKeyboardMarkup:
    """Швидкі дії для звички."""
    builder = InlineKeyboardBuilder()
    
    if not is_done:
        builder.button(text="✅ Виконано", callback_data=f"habit:done:{habit_id}")
        builder.button(text="⏭ Пропустити", callback_data=f"habit:skip:{habit_id}")
    else:
        builder.button(text="↩️ Скасувати", callback_data=f"habit:undone:{habit_id}")
    
    builder.adjust(2)
    return builder.as_markup()


def get_habit_actions(habit_id: int, today_status: str = None) -> InlineKeyboardMarkup:
    """
    Повні дії для звички.
    today_status: None/pending, 'done', 'skipped'
    """
    builder = InlineKeyboardBuilder()
    
    if today_status == 'done':
        builder.button(text="↩️ Скасувати виконання", callback_data=f"habit:undone:{habit_id}")
    elif today_status == 'skipped':
        builder.button(text="↩️ Повернути", callback_data=f"habit:undone:{habit_id}")
    else:
        builder.button(text="✅ Виконано", callback_data=f"habit:done:{habit_id}")
        builder.button(text="⏭ Пропустити", callback_data=f"habit:skip:{habit_id}")
    
    builder.button(text="📊 Статистика", callback_data=f"habit:stats:{habit_id}")
    builder.button(text="✏️ Редагувати", callback_data=f"habit:edit:{habit_id}")
    builder.button(text="🗑 Видалити", callback_data=f"habit:delete:{habit_id}")
    builder.button(text="◀️ Назад", callback_data="habits:list")
    
    if today_status in ('done', 'skipped'):
        builder.adjust(1, 2, 2, 1)
    else:
        builder.adjust(2, 2, 2)
    return builder.as_markup()


def get_frequency_keyboard() -> InlineKeyboardMarkup:
    """Вибір частоти звички."""
    builder = InlineKeyboardBuilder()
    
    builder.button(text="📅 Щодня", callback_data="habit:freq:daily")
    builder.button(text="📅 По буднях (Пн-Пт)", callback_data="habit:freq:weekdays")
    builder.button(text="📅 Обрати дні", callback_data="habit:freq:custom")
    builder.button(text="❌ Скасувати", callback_data="habit:cancel")
    
    builder.adjust(1)
    return builder.as_markup()


def get_weekdays_keyboard(selected: List[int] = None) -> InlineKeyboardMarkup:
    """Вибір днів тижня."""
    selected = selected or []
    builder = InlineKeyboardBuilder()
    
    days = [
        ("Пн", 1), ("Вт", 2), ("Ср", 3), ("Чт", 4),
        ("Пт", 5), ("Сб", 6), ("Нд", 7)
    ]
    
    for name, num in days:
        mark = "✅" if num in selected else "⬜"
        builder.button(text=f"{mark} {name}", callback_data=f"habit:day:{num}")
    
    builder.button(text="✅ Готово", callback_data="habit:days:done")
    
    builder.adjust(4, 3, 1)
    return builder.as_markup()


def get_time_keyboard() -> InlineKeyboardMarkup:
    """Вибір часу нагадування."""
    builder = InlineKeyboardBuilder()
    
    times = [
        ("🌅 06:00", "06:00"),
        ("🌅 07:00", "07:00"),
        ("🌅 08:00", "08:00"),
        ("☀️ 12:00", "12:00"),
        ("🌆 18:00", "18:00"),
        ("🌙 21:00", "21:00"),
    ]
    
    for text, time in times:
        builder.button(text=text, callback_data=f"habit:time:{time}")
    
    builder.button(text="⏰ Ввести час", callback_data="habit:time:custom")
    builder.button(text="⏭ Без часу", callback_data="habit:time:none")
    
    builder.adjust(3, 3, 2)
    return builder.as_markup()


def get_duration_keyboard() -> InlineKeyboardMarkup:
    """Вибір тривалості."""
    builder = InlineKeyboardBuilder()
    
    durations = [
        ("5 хв", 5), ("10 хв", 10), ("15 хв", 15),
        ("20 хв", 20), ("30 хв", 30), ("60 хв", 60),
    ]
    
    for text, mins in durations:
        builder.button(text=text, callback_data=f"habit:duration:{mins}")
    
    builder.button(text="⏭ Не вказувати", callback_data="habit:duration:none")
    
    builder.adjust(3, 3, 1)
    return builder.as_markup()


def get_stats_keyboard(habit_id: int) -> InlineKeyboardMarkup:
    """Клавіатура статистики."""
    builder = InlineKeyboardBuilder()
    
    builder.button(text="📅 Тиждень", callback_data=f"habit:stats_week:{habit_id}")
    builder.button(text="📅 Місяць", callback_data=f"habit:stats_month:{habit_id}")
    builder.button(text="📅 Всі дані", callback_data=f"habit:stats_all:{habit_id}")
    builder.button(text="◀️ Назад", callback_data=f"habit:view:{habit_id}")
    
    builder.adjust(3, 1)
    return builder.as_markup()


def get_delete_confirm(habit_id: int) -> InlineKeyboardMarkup:
    """Підтвердження видалення."""
    builder = InlineKeyboardBuilder()
    
    builder.button(text="✅ Так, видалити", callback_data=f"habit:delete_confirm:{habit_id}")
    builder.button(text="❌ Скасувати", callback_data=f"habit:view:{habit_id}")
    
    builder.adjust(2)
    return builder.as_markup()


# ═══════════════════════════════════════════════════════════════════════════════
#                         EDIT KEYBOARDS FOR HABITS
# ═══════════════════════════════════════════════════════════════════════════════

def get_habit_edit_keyboard(habit_id: int) -> InlineKeyboardMarkup:
    """
    Клавіатура для вибору поля редагування звички.

    Args:
        habit_id: ID звички

    Returns:
        InlineKeyboardMarkup з полями для редагування
    """
    buttons = [
        # Рядок 1: Назва
        [
            InlineKeyboardButton(
                text="📝 Назва",
                callback_data=f"habit:edit_field:{habit_id}:title"
            ),
        ],
        # Рядок 2: Частота та Час
        [
            InlineKeyboardButton(
                text="📅 Частота",
                callback_data=f"habit:edit_field:{habit_id}:frequency"
            ),
            InlineKeyboardButton(
                text="⏰ Час",
                callback_data=f"habit:edit_field:{habit_id}:time"
            ),
        ],
        # Рядок 3: Тривалість та Проєкт
        [
            InlineKeyboardButton(
                text="⏱ Тривалість",
                callback_data=f"habit:edit_field:{habit_id}:duration"
            ),
            InlineKeyboardButton(
                text="📁 Проєкт",
                callback_data=f"habit:edit_field:{habit_id}:parent"
            ),
        ],
        # Рядок 4: Назад
        [
            InlineKeyboardButton(
                text="◀️ Назад",
                callback_data=f"habit:view:{habit_id}"
            ),
        ],
    ]

    return InlineKeyboardMarkup(inline_keyboard=buttons)


def get_frequency_edit_keyboard(habit_id: int) -> InlineKeyboardMarkup:
    """
    Клавіатура для вибору нової частоти звички.

    Args:
        habit_id: ID звички

    Returns:
        InlineKeyboardMarkup з варіантами частоти
    """
    buttons = [
        [
            InlineKeyboardButton(
                text="📅 Щодня",
                callback_data=f"habit:set_frequency:{habit_id}:daily"
            ),
        ],
        [
            InlineKeyboardButton(
                text="📅 По буднях (Пн-Пт)",
                callback_data=f"habit:set_frequency:{habit_id}:weekdays"
            ),
        ],
        [
            InlineKeyboardButton(
                text="📅 Вихідні (Сб-Нд)",
                callback_data=f"habit:set_frequency:{habit_id}:weekends"
            ),
        ],
        [
            InlineKeyboardButton(
                text="📅 Обрати дні",
                callback_data=f"habit:set_frequency:{habit_id}:custom"
            ),
        ],
        [
            InlineKeyboardButton(
                text="◀️ Назад",
                callback_data=f"habit:edit:{habit_id}"
            ),
        ],
    ]

    return InlineKeyboardMarkup(inline_keyboard=buttons)


def get_days_select_keyboard(habit_id: int, selected_days: list = None) -> InlineKeyboardMarkup:
    """
    Клавіатура для вибору днів тижня.

    Args:
        habit_id: ID звички
        selected_days: Список обраних днів (1=Пн, 7=Нд, isoweekday)

    Returns:
        InlineKeyboardMarkup з днями тижня
    """
    if selected_days is None:
        selected_days = []

    days = [
        (1, "Пн"),
        (2, "Вт"),
        (3, "Ср"),
        (4, "Чт"),
        (5, "Пт"),
        (6, "Сб"),
        (7, "Нд"),
    ]

    # Перший рядок: Пн-Чт
    row1 = []
    for day_num, day_name in days[:4]:
        prefix = "✅ " if day_num in selected_days else ""
        row1.append(
            InlineKeyboardButton(
                text=f"{prefix}{day_name}",
                callback_data=f"habit:toggle_day:{habit_id}:{day_num}"
            )
        )

    # Другий рядок: Пт-Нд
    row2 = []
    for day_num, day_name in days[4:]:
        prefix = "✅ " if day_num in selected_days else ""
        row2.append(
            InlineKeyboardButton(
                text=f"{prefix}{day_name}",
                callback_data=f"habit:toggle_day:{habit_id}:{day_num}"
            )
        )

    buttons = [
        row1,
        row2,
        # Кнопка збереження
        [
            InlineKeyboardButton(
                text="✅ Зберегти",
                callback_data=f"habit:save_days:{habit_id}"
            ),
        ],
        # Назад
        [
            InlineKeyboardButton(
                text="◀️ Назад",
                callback_data=f"habit:edit_field:{habit_id}:frequency"
            ),
        ],
    ]

    return InlineKeyboardMarkup(inline_keyboard=buttons)


def get_habit_time_edit_keyboard(habit_id: int) -> InlineKeyboardMarkup:
    """
    Клавіатура для вибору нового часу нагадування.

    Args:
        habit_id: ID звички

    Returns:
        InlineKeyboardMarkup з варіантами часу
    """
    buttons = [
        [
            InlineKeyboardButton(
                text="🌅 06:00",
                callback_data=f"habit:set_time:{habit_id}:06:00"
            ),
            InlineKeyboardButton(
                text="🌅 08:00",
                callback_data=f"habit:set_time:{habit_id}:08:00"
            ),
        ],
        [
            InlineKeyboardButton(
                text="☀️ 12:00",
                callback_data=f"habit:set_time:{habit_id}:12:00"
            ),
            InlineKeyboardButton(
                text="🌆 18:00",
                callback_data=f"habit:set_time:{habit_id}:18:00"
            ),
        ],
        [
            InlineKeyboardButton(
                text="🌙 21:00",
                callback_data=f"habit:set_time:{habit_id}:21:00"
            ),
            InlineKeyboardButton(
                text="🌙 22:00",
                callback_data=f"habit:set_time:{habit_id}:22:00"
            ),
        ],
        [
            InlineKeyboardButton(
                text="⏰ Ввести час",
                callback_data=f"habit:set_time:{habit_id}:custom"
            ),
        ],
        [
            InlineKeyboardButton(
                text="⏭ Без нагадування",
                callback_data=f"habit:set_time:{habit_id}:none"
            ),
        ],
        [
            InlineKeyboardButton(
                text="◀️ Назад",
                callback_data=f"habit:edit:{habit_id}"
            ),
        ],
    ]

    return InlineKeyboardMarkup(inline_keyboard=buttons)


def get_duration_edit_keyboard(habit_id: int) -> InlineKeyboardMarkup:
    """
    Клавіатура для вибору тривалості звички.

    Args:
        habit_id: ID звички

    Returns:
        InlineKeyboardMarkup з варіантами тривалості
    """
    buttons = [
        [
            InlineKeyboardButton(
                text="5 хв",
                callback_data=f"habit:set_duration:{habit_id}:5"
            ),
            InlineKeyboardButton(
                text="10 хв",
                callback_data=f"habit:set_duration:{habit_id}:10"
            ),
            InlineKeyboardButton(
                text="15 хв",
                callback_data=f"habit:set_duration:{habit_id}:15"
            ),
        ],
        [
            InlineKeyboardButton(
                text="20 хв",
                callback_data=f"habit:set_duration:{habit_id}:20"
            ),
            InlineKeyboardButton(
                text="30 хв",
                callback_data=f"habit:set_duration:{habit_id}:30"
            ),
            InlineKeyboardButton(
                text="45 хв",
                callback_data=f"habit:set_duration:{habit_id}:45"
            ),
        ],
        [
            InlineKeyboardButton(
                text="60 хв",
                callback_data=f"habit:set_duration:{habit_id}:60"
            ),
            InlineKeyboardButton(
                text="90 хв",
                callback_data=f"habit:set_duration:{habit_id}:90"
            ),
        ],
        [
            InlineKeyboardButton(
                text="⏱ Ввести",
                callback_data=f"habit:set_duration:{habit_id}:custom"
            ),
        ],
        [
            InlineKeyboardButton(
                text="⏭ Без тривалості",
                callback_data=f"habit:set_duration:{habit_id}:none"
            ),
        ],
        [
            InlineKeyboardButton(
                text="◀️ Назад",
                callback_data=f"habit:edit:{habit_id}"
            ),
        ],
    ]

    return InlineKeyboardMarkup(inline_keyboard=buttons)


def get_parent_select_keyboard(habit_id: int, projects: list) -> InlineKeyboardMarkup:
    """
    Клавіатура для вибору батьківського проєкту.

    Args:
        habit_id: ID звички
        projects: Список проєктів [{'id': int, 'title': str}, ...]

    Returns:
        InlineKeyboardMarkup зі списком проєктів
    """
    buttons = []

    # Додаємо проєкти (максимум 8)
    for project in projects[:8]:
        buttons.append([
            InlineKeyboardButton(
                text=f"📁 {project['title'][:30]}",
                callback_data=f"habit:set_parent:{habit_id}:{project['id']}"
            ),
        ])

    # Кнопка "Без проєкту"
    buttons.append([
        InlineKeyboardButton(
            text="⏭ Без проєкту",
            callback_data=f"habit:set_parent:{habit_id}:none"
        ),
    ])

    # Назад
    buttons.append([
        InlineKeyboardButton(
            text="◀️ Назад",
            callback_data=f"habit:edit:{habit_id}"
        ),
    ])

    return InlineKeyboardMarkup(inline_keyboard=buttons)


def get_habit_view_keyboard(habit_id: int, is_done_today: bool = False) -> InlineKeyboardMarkup:
    """
    Оновлена клавіатура перегляду звички з кнопкою Edit.

    Args:
        habit_id: ID звички
        is_done_today: Чи виконана звичка сьогодні

    Returns:
        InlineKeyboardMarkup для перегляду звички
    """
    buttons = []

    # Рядок 1: Виконано/Пропустити та Редагувати
    row1 = []
    if not is_done_today:
        row1.append(
            InlineKeyboardButton(
                text="✅ Виконано",
                callback_data=f"habit:done:{habit_id}"
            )
        )
        row1.append(
            InlineKeyboardButton(
                text="⏭ Пропустити",
                callback_data=f"habit:skip:{habit_id}"
            )
        )

    row1.append(
        InlineKeyboardButton(
            text="✏️ Редагувати",
            callback_data=f"habit:edit:{habit_id}"
        )
    )
    buttons.append(row1)

    # Рядок 2: Статистика та Видалити
    buttons.append([
        InlineKeyboardButton(
            text="📊 Статистика",
            callback_data=f"habit:stats:{habit_id}"
        ),
        InlineKeyboardButton(
            text="🗑 Видалити",
            callback_data=f"habit:delete:{habit_id}"
        ),
    ])

    # Рядок 3: Назад
    buttons.append([
        InlineKeyboardButton(
            text="◀️ Назад",
            callback_data="habits:list"
        ),
    ])

    return InlineKeyboardMarkup(inline_keyboard=buttons)

