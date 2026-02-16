"""
Базові обробники: /start, /help, /menu, /language.
LifeHub Bot v4.0
"""

from aiogram import Router, F
from aiogram.types import Message, CallbackQuery
from aiogram.filters import Command, CommandStart
from aiogram.fsm.context import FSMContext

from bot.database import queries
from bot.keyboards.reply import get_main_menu
from bot.locales import get_locale
from bot.locales import uk, en

# ═══════════════════════════════════════════════════════════════════════════════
#       BILINGUAL BUTTON TEXT SETS (для F.text.in_() matching)
# ═══════════════════════════════════════════════════════════════════════════════

_CANCEL_TEXTS = {uk.BUTTONS['cancel'], en.BUTTONS['cancel']}
_SKIP_TEXTS = {uk.BUTTONS['skip'], en.BUTTONS['skip']}
_TODAY_TEXTS = {uk.BUTTONS['nav_today'], en.BUTTONS['nav_today']}
_TASKS_TEXTS = {uk.BUTTONS['nav_tasks'], en.BUTTONS['nav_tasks']}
_GOALS_TEXTS = {uk.BUTTONS['nav_goals'], en.BUTTONS['nav_goals']}
_HABITS_TEXTS = {uk.BUTTONS['nav_habits'], en.BUTTONS['nav_habits']}
_BOOKS_TEXTS = {uk.BUTTONS['nav_books'], en.BUTTONS['nav_books']}
_SETTINGS_TEXTS = {uk.BUTTONS['nav_settings'], en.BUTTONS['nav_settings']}

router = Router()


async def _get_lang(user_id: int) -> str:
    """Отримати мову користувача."""
    return await queries.get_user_language(user_id)


@router.message(CommandStart())
async def cmd_start(message: Message, state: FSMContext):
    """Обробник /start."""
    await state.clear()

    user_id = message.from_user.id

    # Створюємо налаштування якщо немає
    settings = await queries.get_user_settings(user_id)
    if not settings:
        await queries.upsert_user_settings(user_id, language='uk')

    lang = await _get_lang(user_id)
    locale = get_locale(lang)

    await message.answer(
        locale.WELCOME,
        parse_mode="HTML",
        reply_markup=get_main_menu(lang)
    )


@router.message(Command("help"))
async def cmd_help(message: Message):
    """Обробник /help."""
    lang = await _get_lang(message.from_user.id)
    locale = get_locale(lang)

    await message.answer(
        locale.HELP,
        parse_mode="HTML"
    )


@router.message(Command("menu"))
async def cmd_menu(message: Message, state: FSMContext):
    """Обробник /menu."""
    await state.clear()
    lang = await _get_lang(message.from_user.id)
    locale = get_locale(lang)

    await message.answer(
        locale.COMMON['main_menu'],
        parse_mode="HTML",
        reply_markup=get_main_menu(lang)
    )


# ═══════════════════════════════════════════════════════════════════════════════
#                         ОБРОБКА КНОПОК МЕНЮ
# ═══════════════════════════════════════════════════════════════════════════════

@router.message(F.text.in_(_TODAY_TEXTS))
async def btn_today(message: Message):
    """Кнопка Сьогодні → /today."""
    from bot.handlers.today import cmd_today
    await cmd_today(message)


@router.message(F.text.in_(_TASKS_TEXTS))
async def btn_tasks(message: Message):
    """Кнопка Задачі → всі задачі."""
    from bot.handlers.tasks import cmd_tasks_all
    await cmd_tasks_all(message)


@router.message(F.text.in_(_GOALS_TEXTS))
async def btn_goals(message: Message):
    """Кнопка Цілі → /goals."""
    from bot.handlers.goals import cmd_goals
    await cmd_goals(message)


@router.message(F.text.in_(_HABITS_TEXTS))
async def btn_habits(message: Message):
    """Кнопка Звички → всі звички."""
    from bot.handlers.habits import cmd_habits_all
    await cmd_habits_all(message)


@router.message(F.text.in_(_BOOKS_TEXTS))
async def btn_books(message: Message):
    """Кнопка Книги → /books."""
    lang = await _get_lang(message.from_user.id)
    locale = get_locale(lang)
    await message.answer(locale.COMMON['books_stub'], parse_mode="HTML")


@router.message(F.text.in_(_SETTINGS_TEXTS))
async def btn_settings(message: Message, state: FSMContext):
    """Кнопка Налаштування → /settings."""
    from bot.handlers.settings import cmd_settings
    await cmd_settings(message, state)


# ═══════════════════════════════════════════════════════════════════════════════
#                         ОБРОБКА СКАСУВАННЯ
# ═══════════════════════════════════════════════════════════════════════════════

@router.message(F.text.in_(_CANCEL_TEXTS))
async def cancel_action(message: Message, state: FSMContext):
    """Скасування поточної дії."""
    lang = await _get_lang(message.from_user.id)
    locale = get_locale(lang)

    current_state = await state.get_state()

    if current_state is not None:
        await state.clear()
        await message.answer(
            locale.CANCELLED,
            reply_markup=get_main_menu(lang)
        )
    else:
        await message.answer(
            locale.COMMON['no_active_action'],
            reply_markup=get_main_menu(lang)
        )


@router.callback_query(F.data.endswith(":cancel"))
async def callback_cancel(callback: CallbackQuery, state: FSMContext):
    """Скасування через inline кнопку."""
    lang = await _get_lang(callback.from_user.id)
    locale = get_locale(lang)

    await state.clear()
    await callback.message.edit_text(locale.CANCELLED)
    await callback.answer()


# ═══════════════════════════════════════════════════════════════════════════════
#                     НАВІГАЦІЙНІ CALLBACKS (nav:*)
# ═══════════════════════════════════════════════════════════════════════════════

@router.callback_query(F.data == "nav:today")
async def nav_today(callback: CallbackQuery):
    """Перехід до Сьогодні."""
    from bot.handlers.today import cmd_today
    await cmd_today(callback.message, user_id=callback.from_user.id)
    await callback.answer()


@router.callback_query(F.data == "nav:tasks")
async def nav_tasks(callback: CallbackQuery):
    """Перехід до Задач."""
    from bot.handlers.tasks import cmd_tasks
    await cmd_tasks(callback.message, user_id=callback.from_user.id)
    await callback.answer()


@router.callback_query(F.data == "nav:goals")
async def nav_goals(callback: CallbackQuery):
    """Перехід до Цілей."""
    from bot.handlers.goals import cmd_goals
    await cmd_goals(callback.message, user_id=callback.from_user.id)
    await callback.answer()


@router.callback_query(F.data == "nav:habits")
async def nav_habits(callback: CallbackQuery):
    """Перехід до Звичок."""
    from bot.handlers.habits import cmd_habits
    await cmd_habits(callback.message, user_id=callback.from_user.id)
    await callback.answer()


# ═══════════════════════════════════════════════════════════════════════════════
#                         МОВА (redirect до Settings)
# ═══════════════════════════════════════════════════════════════════════════════

@router.message(Command("language"))
async def cmd_language(message: Message, state: FSMContext):
    """Вибір мови → перенаправлення в Налаштування."""
    from bot.handlers.settings import cmd_settings
    await cmd_settings(message, state)


@router.callback_query(F.data.startswith("lang:"))
async def callback_language(callback: CallbackQuery):
    """Зміна мови (зворотна сумісність)."""
    lang = callback.data.split(":")[1]
    user_id = callback.from_user.id

    await queries.upsert_user_settings(user_id, language=lang)

    # Reload locale after change
    locale = get_locale(lang)
    lang_names = {'uk': 'Українська', 'en': 'English'}
    await callback.message.edit_text(
        locale.COMMON['language_changed'].format(lang=lang_names.get(lang, lang))
    )
    await callback.answer()
