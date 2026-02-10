"""
Inline клавіатури для цілей.
LifeHub Bot v4.0
"""

from aiogram.types import InlineKeyboardMarkup, InlineKeyboardButton
from aiogram.utils.keyboard import InlineKeyboardBuilder
from typing import List, Dict, Any


def get_goals_list(goals: List[Dict[str, Any]]) -> InlineKeyboardMarkup:
    """Список цілей деревом — підпроєкти з відступом."""
    builder = InlineKeyboardBuilder()
    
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
    
    def _add_goal_button(goal, depth=0):
        emoji = type_emojis.get(goal['goal_type'], '📌')
        indent = "  " * depth
        
        if goal['goal_type'] == 'project':
            progress = goal.get('progress', 0)
            label = f"{indent}{emoji} {goal['title'][:22]} [{progress}%]"
        elif goal['goal_type'] == 'target':
            current = goal.get('current_value', 0) or 0
            target_v = goal.get('target_value', 1) or 1
            label = f"{indent}{emoji} {goal['title'][:20]} ({current}/{target_v})"
        else:
            label = f"{indent}{emoji} {goal['title'][:25]}"
        
        builder.button(text=label, callback_data=f"goal:view:{goal['id']}")
        
        for child in children_map.get(goal['id'], []):
            _add_goal_button(child, depth + 1)
    
    for g in root_goals:
        _add_goal_button(g)
    
    builder.adjust(1)
    builder.row(InlineKeyboardButton(text="➕ Додати ціль", callback_data="goal:add"))
    
    return builder.as_markup()


def get_goal_type_keyboard() -> InlineKeyboardMarkup:
    """Вибір типу цілі."""
    builder = InlineKeyboardBuilder()
    
    builder.button(text="📁 Проєкт", callback_data="goal:type:project")
    builder.button(text="🎯 Ціль (Target)", callback_data="goal:type:target")
    builder.button(text="📊 Метрика", callback_data="goal:type:metric")
    builder.button(text="❌ Скасувати", callback_data="goal:cancel")
    
    builder.adjust(1)
    return builder.as_markup()


def get_goal_actions(goal_id: int, goal_type: str, status: str = 'active') -> InlineKeyboardMarkup:
    """Дії для цілі, адаптовані під тип."""
    builder = InlineKeyboardBuilder()
    
    if goal_type == 'project':
        builder.button(text="📋 Задачі", callback_data=f"goal:tasks:{goal_id}")
        builder.button(text="🎯 Дочірні цілі", callback_data=f"goal:children:{goal_id}")
    elif goal_type in ('target', 'metric'):
        builder.button(text="➕ Додати запис", callback_data=f"goal:entry:{goal_id}")
        builder.button(text="📊 Історія", callback_data=f"goal:history:{goal_id}")
    elif goal_type == 'habit':
        # Звичка — показуємо Виконано/Пропустити замість Завершити
        builder.button(text="✅ Виконано", callback_data=f"habit:done:{goal_id}")
        builder.button(text="⏭ Пропустити", callback_data=f"habit:skip:{goal_id}")
        builder.button(text="📊 Статистика", callback_data=f"habit:stats:{goal_id}")
    
    # Завершити — тільки для НЕ-звичок (звички ongoing, не завершуються)
    if goal_type != 'habit':
        if status == 'completed':
            builder.button(text="↩️ Відновити", callback_data=f"goal:restore:{goal_id}")
        else:
            builder.button(text="✅ Завершити", callback_data=f"goal:complete:{goal_id}")
    else:
        # Для звичок — архівувати замість завершити
        if status == 'completed':
            builder.button(text="↩️ Відновити", callback_data=f"goal:restore:{goal_id}")
        else:
            builder.button(text="📦 Архівувати", callback_data=f"goal:complete:{goal_id}")
    
    builder.button(text="✏️ Редагувати", callback_data=f"goal:edit:{goal_id}")
    builder.button(text="🗑 Видалити", callback_data=f"goal:delete:{goal_id}")
    builder.button(text="◀️ Назад", callback_data="goals:list")
    
    if goal_type == 'habit':
        builder.adjust(2, 1, 1, 2, 1)
    else:
        builder.adjust(2, 2, 2)
    return builder.as_markup()


def get_parent_keyboard(projects: List[Dict[str, Any]]) -> InlineKeyboardMarkup:
    """Вибір батьківського проєкту."""
    builder = InlineKeyboardBuilder()
    
    for project in projects[:10]:
        builder.button(
            text=f"📁 {project['title'][:25]}",
            callback_data=f"goal:parent:{project['id']}"
        )
    
    builder.button(text="⏭ Без батьківського", callback_data="goal:parent:none")
    
    builder.adjust(1)
    return builder.as_markup()


def get_domain_tags_keyboard(selected: List[str] = None) -> InlineKeyboardMarkup:
    """Вибір тегів доменів."""
    selected = selected or []
    builder = InlineKeyboardBuilder()
    
    domains = [
        ("🏃 Health", "health"),
        ("📚 Learning", "learning"),
        ("💼 Career", "career"),
        ("💰 Finance", "finance"),
        ("👥 Relationships", "relationships"),
        ("🌱 Growth", "growth"),
    ]
    
    for name, tag in domains:
        mark = "✅" if tag in selected else "⬜"
        builder.button(text=f"{mark} {name}", callback_data=f"goal:tag:{tag}")
    
    builder.button(text="✅ Готово", callback_data="goal:tags:done")
    
    builder.adjust(2, 2, 2, 1)
    return builder.as_markup()


def get_deadline_keyboard() -> InlineKeyboardMarkup:
    """Вибір дедлайну для цілі."""
    builder = InlineKeyboardBuilder()
    
    builder.button(text="📅 Цей місяць", callback_data="goal:deadline:month")
    builder.button(text="📅 Квартал", callback_data="goal:deadline:quarter")
    builder.button(text="📅 Рік", callback_data="goal:deadline:year")
    builder.button(text="📅 Ввести дату", callback_data="goal:deadline:custom")
    builder.button(text="⏭ Без дедлайну", callback_data="goal:deadline:none")
    
    builder.adjust(2, 2, 1)
    return builder.as_markup()


def get_delete_confirm(goal_id: int) -> InlineKeyboardMarkup:
    """Підтвердження видалення."""
    builder = InlineKeyboardBuilder()
    
    builder.button(text="✅ Так, видалити", callback_data=f"goal:delete_confirm:{goal_id}")
    builder.button(text="❌ Скасувати", callback_data=f"goal:view:{goal_id}")
    
    builder.adjust(2)
    return builder.as_markup()


# ═══════════════════════════════════════════════════════════════════════════════
#                         EDIT KEYBOARDS FOR GOALS
# ═══════════════════════════════════════════════════════════════════════════════

def get_goal_edit_keyboard(goal_id: int, goal_type: str) -> InlineKeyboardMarkup:
    """
    Клавіатура для вибору поля редагування цілі.
    Поля залежать від типу цілі.

    Args:
        goal_id: ID цілі
        goal_type: Тип цілі (project, habit, target, metric)

    Returns:
        InlineKeyboardMarkup з полями для редагування
    """
    buttons = [
        # Рядок 1: Назва та Опис (для всіх типів)
        [
            InlineKeyboardButton(
                text="📝 Назва",
                callback_data=f"goal:edit_field:{goal_id}:title"
            ),
            InlineKeyboardButton(
                text="📄 Опис",
                callback_data=f"goal:edit_field:{goal_id}:description"
            ),
        ],
        # Рядок 2: Дедлайн (для всіх типів)
        [
            InlineKeyboardButton(
                text="📅 Дедлайн",
                callback_data=f"goal:edit_field:{goal_id}:deadline"
            ),
        ],
    ]

    # Додаткові поля залежно від типу
    if goal_type == 'target':
        # Target: цільове значення та одиниця
        buttons.append([
            InlineKeyboardButton(
                text="🎯 Ціль",
                callback_data=f"goal:edit_field:{goal_id}:target_value"
            ),
            InlineKeyboardButton(
                text="📏 Одиниця",
                callback_data=f"goal:edit_field:{goal_id}:unit"
            ),
        ])
    elif goal_type == 'metric':
        # Metric: діапазон та одиниця
        buttons.append([
            InlineKeyboardButton(
                text="📊 Діапазон",
                callback_data=f"goal:edit_field:{goal_id}:range"
            ),
            InlineKeyboardButton(
                text="📏 Одиниця",
                callback_data=f"goal:edit_field:{goal_id}:unit"
            ),
        ])

    # Теги (для всіх типів)
    buttons.append([
        InlineKeyboardButton(
            text="🏷 Теги",
            callback_data=f"goal:edit_field:{goal_id}:tags"
        ),
    ])

    # Назад
    buttons.append([
        InlineKeyboardButton(
            text="◀️ Назад",
            callback_data=f"goal:view:{goal_id}"
        ),
    ])

    return InlineKeyboardMarkup(inline_keyboard=buttons)


def get_tags_edit_keyboard(goal_id: int, selected_tags: list = None) -> InlineKeyboardMarkup:
    """
    Клавіатура для вибору тегів (доменів).

    Args:
        goal_id: ID цілі
        selected_tags: Список вже обраних тегів

    Returns:
        InlineKeyboardMarkup зі списком тегів
    """
    if selected_tags is None:
        selected_tags = []

    # Доступні домени
    domains = [
        ('health', "🏃 Здоров'я"),
        ('learning', "📚 Навчання"),
        ('career', "💼 Кар'єра"),
        ('finance', "💰 Фінанси"),
        ('relationships', "👥 Стосунки"),
        ('growth', "🌱 Розвиток"),
        ('home', "🏠 Дім"),
    ]

    buttons = []

    # Створюємо кнопки по 2 в рядок
    for i in range(0, len(domains), 2):
        row = []
        for j in range(2):
            if i + j < len(domains):
                tag_key, tag_name = domains[i + j]
                # Позначаємо обрані теги галочкою
                prefix = "✅ " if tag_key in selected_tags else ""
                row.append(
                    InlineKeyboardButton(
                        text=f"{prefix}{tag_name}",
                        callback_data=f"goal:toggle_tag:{goal_id}:{tag_key}"
                    )
                )
        buttons.append(row)

    # Кнопка збереження
    buttons.append([
        InlineKeyboardButton(
            text="✅ Зберегти",
            callback_data=f"goal:save_tags:{goal_id}"
        ),
    ])

    # Назад
    buttons.append([
        InlineKeyboardButton(
            text="◀️ Назад",
            callback_data=f"goal:edit:{goal_id}"
        ),
    ])

    return InlineKeyboardMarkup(inline_keyboard=buttons)


def get_goals_filter_keyboard(current_filter: str = 'active') -> InlineKeyboardMarkup:
    """
    Клавіатура для фільтрації списку цілей.

    Args:
        current_filter: Поточний фільтр (active, completed, all)

    Returns:
        InlineKeyboardMarkup з кнопками фільтрів
    """
    filters = [
        ('active', "📋 Активні"),
        ('completed', "✅ Завершені"),
        ('all', "📊 Всі"),
    ]

    buttons = []
    row = []

    for filter_key, filter_name in filters:
        # Позначаємо поточний фільтр
        prefix = "• " if filter_key == current_filter else ""
        row.append(
            InlineKeyboardButton(
                text=f"{prefix}{filter_name}",
                callback_data=f"goals:filter:{filter_key}"
            )
        )

    buttons.append(row)

    return InlineKeyboardMarkup(inline_keyboard=buttons)


def get_goal_view_keyboard(goal_id: int, goal_type: str, is_completed: bool = False) -> InlineKeyboardMarkup:
    """
    Оновлена клавіатура перегляду цілі з кнопкою Edit.

    Args:
        goal_id: ID цілі
        goal_type: Тип цілі
        is_completed: Чи завершена ціль

    Returns:
        InlineKeyboardMarkup для перегляду цілі
    """
    buttons = []

    # Рядок 1: Дії залежно від типу та статусу
    row1 = []

    if goal_type in ('target', 'metric') and not is_completed:
        # Для target/metric — кнопка додавання запису
        row1.append(
            InlineKeyboardButton(
                text="📊 Додати запис",
                callback_data=f"goal:add_entry:{goal_id}"
            )
        )

    row1.append(
        InlineKeyboardButton(
            text="✏️ Редагувати",
            callback_data=f"goal:edit:{goal_id}"
        )
    )
    buttons.append(row1)

    # Рядок 2: Завершити/Відновити та Видалити
    row2 = []
    if is_completed:
        row2.append(
            InlineKeyboardButton(
                text="📋 Відновити",
                callback_data=f"goal:restore:{goal_id}"
            )
        )
    else:
        row2.append(
            InlineKeyboardButton(
                text="✅ Завершити",
                callback_data=f"goal:complete:{goal_id}"
            )
        )

    row2.append(
        InlineKeyboardButton(
            text="🗑 Видалити",
            callback_data=f"goal:delete:{goal_id}"
        )
    )
    buttons.append(row2)

    # Рядок 3: Назад
    buttons.append([
        InlineKeyboardButton(
            text="◀️ Назад",
            callback_data="goals:list"
        ),
    ])

    return InlineKeyboardMarkup(inline_keyboard=buttons)


def get_deadline_goal_keyboard(goal_id: int) -> InlineKeyboardMarkup:
    """
    Клавіатура для вибору дедлайну цілі.

    Args:
        goal_id: ID цілі

    Returns:
        InlineKeyboardMarkup з варіантами дедлайнів
    """
    buttons = [
        [
            InlineKeyboardButton(
                text="📅 Цей тиждень",
                callback_data=f"goal:set_deadline:{goal_id}:week"
            ),
            InlineKeyboardButton(
                text="📅 Цей місяць",
                callback_data=f"goal:set_deadline:{goal_id}:month"
            ),
        ],
        [
            InlineKeyboardButton(
                text="📅 Квартал",
                callback_data=f"goal:set_deadline:{goal_id}:quarter"
            ),
            InlineKeyboardButton(
                text="📅 Рік",
                callback_data=f"goal:set_deadline:{goal_id}:year"
            ),
        ],
        [
            InlineKeyboardButton(
                text="📅 Ввести дату",
                callback_data=f"goal:set_deadline:{goal_id}:custom"
            ),
        ],
        [
            InlineKeyboardButton(
                text="⏭ Без дедлайну",
                callback_data=f"goal:set_deadline:{goal_id}:none"
            ),
        ],
        [
            InlineKeyboardButton(
                text="◀️ Назад",
                callback_data=f"goal:edit:{goal_id}"
            ),
        ],
    ]

    return InlineKeyboardMarkup(inline_keyboard=buttons)
