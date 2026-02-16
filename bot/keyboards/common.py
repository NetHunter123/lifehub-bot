"""
Загальні inline клавіатури.
Вибір мови, підтвердження, тощо.
"""

from aiogram.types import InlineKeyboardMarkup, InlineKeyboardButton
from aiogram.utils.keyboard import InlineKeyboardBuilder
from bot.locales import t


def get_language_keyboard() -> InlineKeyboardMarkup:
    """Клавіатура вибору мови."""
    builder = InlineKeyboardBuilder()
    
    builder.row(
        InlineKeyboardButton(text="🇺🇦 Українська", callback_data="lang:uk"),
        InlineKeyboardButton(text="🇬🇧 English", callback_data="lang:en"),
    )
    builder.row(
        InlineKeyboardButton(text="🇷🇺 Русский", callback_data="lang:ru"),
        InlineKeyboardButton(text="🇩🇪 Deutsch", callback_data="lang:de"),
    )
    
    return builder.as_markup()


def get_confirm_keyboard(lang: str, action_data: str) -> InlineKeyboardMarkup:
    """
    Клавіатура підтвердження дії.
    
    Args:
        lang: Код мови
        action_data: Дані для callback (наприклад, "delete:5")
    """
    builder = InlineKeyboardBuilder()
    builder.row(
        InlineKeyboardButton(
            text=t("MENU.yes", lang),
            callback_data=f"confirm:{action_data}"
        ),
        InlineKeyboardButton(
            text=t("MENU.no", lang),
            callback_data="cancel"
        )
    )
    return builder.as_markup()


def get_back_keyboard(lang: str, callback_data: str = "menu:main") -> InlineKeyboardMarkup:
    """Кнопка назад."""
    builder = InlineKeyboardBuilder()
    builder.add(
        InlineKeyboardButton(
            text=t("MENU.back", lang),
            callback_data=callback_data
        )
    )
    return builder.as_markup()


# ═══════════════════════════════════════════════════════════════════════════════
#                    POST-CREATION KEYBOARDS ("Що далі?")
# ═══════════════════════════════════════════════════════════════════════════════

def get_after_task_created(goal_id: int = None) -> InlineKeyboardMarkup:
    """Клавіатура після створення задачі."""
    builder = InlineKeyboardBuilder()
    builder.button(text="➕ Ще задачу", callback_data="task:add")
    builder.button(text="📋 Мої задачі", callback_data="nav:tasks")
    builder.button(text="📅 Сьогодні", callback_data="nav:today")
    if goal_id:
        builder.button(text="📁 До проєкту", callback_data=f"goal:view:{goal_id}")
    builder.adjust(2)
    return builder.as_markup()


def get_after_goal_created(goal_type: str, goal_id: int = None) -> InlineKeyboardMarkup:
    """Клавіатура після створення цілі."""
    builder = InlineKeyboardBuilder()
    if goal_type == 'project':
        builder.button(text="➕ Задачу в проєкт", callback_data="task:add")
        builder.button(text="➕ Звичку в проєкт", callback_data="habit:add")
    builder.button(text="➕ Ще ціль", callback_data="goal:add")
    builder.button(text="🎯 Мої цілі", callback_data="nav:goals")
    builder.button(text="📅 Сьогодні", callback_data="nav:today")
    builder.adjust(2)
    return builder.as_markup()


def get_after_habit_created() -> InlineKeyboardMarkup:
    """Клавіатура після створення звички."""
    builder = InlineKeyboardBuilder()
    builder.button(text="➕ Ще звичку", callback_data="habit:add")
    builder.button(text="✅ Мої звички", callback_data="nav:habits")
    builder.button(text="📅 Сьогодні", callback_data="nav:today")
    builder.adjust(2)
    return builder.as_markup()
