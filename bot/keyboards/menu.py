"""
Inline клавіатури меню.
"""

from aiogram.types import InlineKeyboardMarkup, InlineKeyboardButton
from aiogram.utils.keyboard import InlineKeyboardBuilder
from bot.locales import t


def get_main_menu_keyboard(lang: str = 'uk') -> InlineKeyboardMarkup:
    """Головне меню бота."""
    builder = InlineKeyboardBuilder()

    builder.row(
        InlineKeyboardButton(text=t("MENU.tasks", lang), callback_data="menu:tasks"),
        InlineKeyboardButton(text=t("MENU.goals", lang), callback_data="menu:goals")
    )
    builder.row(
        InlineKeyboardButton(text=t("MENU.habits", lang), callback_data="menu:habits"),
        InlineKeyboardButton(text=t("MENU.books", lang), callback_data="menu:books")
    )
    builder.row(
        InlineKeyboardButton(text=t("MENU.words", lang), callback_data="menu:words"),
        InlineKeyboardButton(text=t("MENU.stats", lang), callback_data="menu:stats")
    )
    builder.row(
        InlineKeyboardButton(text=t("MENU.settings", lang), callback_data="menu:settings")
    )

    return builder.as_markup()


def get_back_to_menu_keyboard(lang: str = 'uk') -> InlineKeyboardMarkup:
    """Кнопка повернення до меню."""
    builder = InlineKeyboardBuilder()
    builder.add(
        InlineKeyboardButton(
            text=t("MENU.back_menu", lang),
            callback_data="menu:main"
        )
    )
    return builder.as_markup()
