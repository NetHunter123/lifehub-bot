"""
Reply клавіатури (постійне меню).
LifeHub Bot v4.0 — dynamic localization
"""

from aiogram.types import ReplyKeyboardMarkup, KeyboardButton, ReplyKeyboardRemove

from bot.locales import get_locale


def get_main_menu(lang: str = 'uk') -> ReplyKeyboardMarkup:
    """Головне меню (локалізоване)."""
    b = get_locale(lang).BUTTONS
    return ReplyKeyboardMarkup(
        keyboard=[
            [
                KeyboardButton(text=b['nav_today']),
                KeyboardButton(text=b['nav_tasks']),
            ],
            [
                KeyboardButton(text=b['nav_goals']),
                KeyboardButton(text=b['nav_habits']),
            ],
            [
                KeyboardButton(text=b['nav_books']),
                KeyboardButton(text=b['nav_settings']),
            ],
        ],
        resize_keyboard=True,
        input_field_placeholder=b['input_placeholder']
    )


def get_cancel_keyboard(lang: str = 'uk') -> ReplyKeyboardMarkup:
    """Клавіатура зі скасуванням."""
    b = get_locale(lang).BUTTONS
    return ReplyKeyboardMarkup(
        keyboard=[
            [KeyboardButton(text=b['cancel'])]
        ],
        resize_keyboard=True
    )


def get_skip_cancel_keyboard(lang: str = 'uk') -> ReplyKeyboardMarkup:
    """Клавіатура з пропуском і скасуванням."""
    b = get_locale(lang).BUTTONS
    return ReplyKeyboardMarkup(
        keyboard=[
            [
                KeyboardButton(text=b['skip']),
                KeyboardButton(text=b['cancel'])
            ]
        ],
        resize_keyboard=True
    )


def get_confirm_keyboard(lang: str = 'uk') -> ReplyKeyboardMarkup:
    """Клавіатура підтвердження."""
    b = get_locale(lang).BUTTONS
    return ReplyKeyboardMarkup(
        keyboard=[
            [
                KeyboardButton(text=b['confirm']),
                KeyboardButton(text=b['cancel'])
            ]
        ],
        resize_keyboard=True
    )


def get_yes_no_keyboard(lang: str = 'uk') -> ReplyKeyboardMarkup:
    """Клавіатура Так/Ні."""
    b = get_locale(lang).BUTTONS
    return ReplyKeyboardMarkup(
        keyboard=[
            [
                KeyboardButton(text=b['reply_yes']),
                KeyboardButton(text=b['reply_no'])
            ]
        ],
        resize_keyboard=True
    )


def remove_keyboard() -> ReplyKeyboardRemove:
    """Видалити клавіатуру."""
    return ReplyKeyboardRemove()
