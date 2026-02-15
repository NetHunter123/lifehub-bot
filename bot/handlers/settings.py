"""
Обробники налаштувань.
LifeHub Bot v4.0

Включає:
- Мова інтерфейсу
- Час ранкового огляду
- Час вечірнього підсумку
- Часовий пояс
- Сповіщення on/off
"""

import re
from aiogram import Router, F
from aiogram.types import Message, CallbackQuery
from aiogram.filters import Command
from aiogram.fsm.context import FSMContext
from aiogram.utils.keyboard import InlineKeyboardBuilder
from aiogram.types import InlineKeyboardMarkup, InlineKeyboardButton

from bot.database import queries
from bot.keyboards.reply import get_main_menu
from bot.locales import get_locale
from bot.states.states import Settings


router = Router()

TIME_PATTERN = re.compile(r'^(\d{1,2}):(\d{2})$')

# Доступні часові пояси
TIMEZONES = [
    ("🇩🇪 Berlin (CET)", "Europe/Berlin"),
    ("🇺🇦 Kyiv (EET)", "Europe/Kyiv"),
    ("🇬🇧 London (GMT)", "Europe/London"),
    ("🇺🇸 New York (EST)", "America/New_York"),
]


async def _get_lang(user_id: int) -> str:
    """Отримати мову користувача."""
    return await queries.get_user_language(user_id)


# ╔════════════════════════════════════════════════════════════════════════════╗
# ║                          ГОЛОВНЕ МЕНЮ НАЛАШТУВАНЬ                            ║
# ╚════════════════════════════════════════════════════════════════════════════╝

def _get_settings_keyboard(settings: dict, locale) -> InlineKeyboardMarkup:
    """Клавіатура налаштувань з поточними значеннями."""
    builder = InlineKeyboardBuilder()

    lang = settings.get('language', 'uk')
    lang_label = {'uk': '🇺🇦 Українська', 'en': '🇬🇧 English'}.get(lang, lang)

    morning = settings.get('morning_time') or None
    evening = settings.get('evening_time') or None
    tz = settings.get('timezone', 'Europe/Berlin')
    tz_short = tz.split('/')[-1].replace('_', ' ')

    builder.button(
        text=locale.SETTINGS['btn_language'].format(label=lang_label),
        callback_data="settings:language"
    )
    builder.button(
        text=locale.SETTINGS['btn_morning'].format(
            time=morning or locale.SETTINGS['disabled']
        ),
        callback_data="settings:morning"
    )
    builder.button(
        text=locale.SETTINGS['btn_evening'].format(
            time=evening or locale.SETTINGS['disabled']
        ),
        callback_data="settings:evening"
    )
    builder.button(
        text=locale.SETTINGS['btn_timezone'].format(tz=tz_short),
        callback_data="settings:timezone"
    )
    builder.button(
        text=locale.SETTINGS['btn_test'],
        callback_data="settings:test_notifications"
    )

    builder.adjust(1)
    return builder.as_markup()


@router.message(Command("settings"))
async def cmd_settings(message: Message, state: FSMContext, user_id: int = None):
    """Показати налаштування."""
    await state.clear()
    user_id = user_id or message.from_user.id

    settings = await queries.get_user_settings(user_id)
    if not settings:
        await queries.upsert_user_settings(user_id, language='uk')
        settings = await queries.get_user_settings(user_id)

    lang = await _get_lang(user_id)
    locale = get_locale(lang)

    await message.answer(
        locale.SETTINGS['title'],
        parse_mode="HTML",
        reply_markup=_get_settings_keyboard(settings, locale)
    )


@router.callback_query(F.data == "settings:back")
async def callback_settings_back(callback: CallbackQuery, state: FSMContext):
    """Повернутися до налаштувань."""
    await state.clear()
    user_id = callback.from_user.id
    lang = await _get_lang(user_id)
    locale = get_locale(lang)
    settings = await queries.get_user_settings(user_id)

    await callback.message.edit_text(
        locale.SETTINGS['title'],
        parse_mode="HTML",
        reply_markup=_get_settings_keyboard(settings, locale)
    )
    await callback.answer()


# ╔════════════════════════════════════════════════════════════════════════════╗
# ║                                МОВА                                          ║
# ╚════════════════════════════════════════════════════════════════════════════╝

@router.callback_query(F.data == "settings:language")
async def callback_settings_language(callback: CallbackQuery):
    """Вибір мови."""
    user_id = callback.from_user.id
    lang = await _get_lang(user_id)
    locale = get_locale(lang)

    builder = InlineKeyboardBuilder()
    builder.button(text="🇺🇦 Українська", callback_data="settings:set_lang:uk")
    builder.button(text="🇬🇧 English", callback_data="settings:set_lang:en")
    builder.button(text="◀️", callback_data="settings:back")
    builder.adjust(2, 1)

    await callback.message.edit_text(
        locale.SETTINGS['choose_language'],
        parse_mode="HTML",
        reply_markup=builder.as_markup()
    )
    await callback.answer()


@router.callback_query(F.data.startswith("settings:set_lang:"))
async def callback_set_language(callback: CallbackQuery):
    """Зміна мови."""
    lang = callback.data.split(":")[-1]
    user_id = callback.from_user.id

    await queries.upsert_user_settings(user_id, language=lang)

    # Після зміни мови використовуємо нову locale
    locale = get_locale(lang)
    lang_names = {'uk': 'Українська', 'en': 'English'}
    await callback.answer(
        locale.SETTINGS['language_changed'].format(lang=lang_names.get(lang, lang)),
        show_alert=True
    )

    settings = await queries.get_user_settings(user_id)
    await callback.message.edit_text(
        locale.SETTINGS['title'],
        parse_mode="HTML",
        reply_markup=_get_settings_keyboard(settings, locale)
    )


# ╔════════════════════════════════════════════════════════════════════════════╗
# ║                          РАНКОВИЙ ОГЛЯД                                      ║
# ╚════════════════════════════════════════════════════════════════════════════╝

@router.callback_query(F.data == "settings:morning")
async def callback_settings_morning(callback: CallbackQuery):
    """Вибір часу ранкового огляду."""
    user_id = callback.from_user.id
    lang = await _get_lang(user_id)
    locale = get_locale(lang)

    builder = InlineKeyboardBuilder()

    for time in ["06:00", "07:00", "07:30", "08:00", "08:30", "09:00"]:
        builder.button(text=time, callback_data=f"settings:set_morning:{time}")
    builder.button(text=locale.SETTINGS['morning_other'], callback_data="settings:morning_custom")
    builder.button(text=locale.SETTINGS['morning_off'], callback_data="settings:set_morning:off")
    builder.button(text="◀️", callback_data="settings:back")

    builder.adjust(3, 3, 2, 1)

    await callback.message.edit_text(
        locale.SETTINGS['morning_prompt'],
        parse_mode="HTML",
        reply_markup=builder.as_markup()
    )
    await callback.answer()


@router.callback_query(F.data.startswith("settings:set_morning:"))
async def callback_set_morning(callback: CallbackQuery):
    """Встановити час ранкового огляду."""
    value = callback.data.split(":")[-1]
    user_id = callback.from_user.id
    lang = await _get_lang(user_id)
    locale = get_locale(lang)

    new_time = None if value == "off" else value
    await queries.upsert_user_settings(user_id, morning_time=new_time)

    await _reschedule_notifications(user_id, callback.bot)

    label = locale.SETTINGS['disabled'] if value == "off" else value
    await callback.answer(
        locale.SETTINGS['morning_set'].format(time=label),
        show_alert=True
    )

    settings = await queries.get_user_settings(user_id)
    await callback.message.edit_text(
        locale.SETTINGS['title'],
        parse_mode="HTML",
        reply_markup=_get_settings_keyboard(settings, locale)
    )


@router.callback_query(F.data == "settings:morning_custom")
async def callback_morning_custom(callback: CallbackQuery, state: FSMContext):
    """Кастомний час ранкового огляду."""
    user_id = callback.from_user.id
    lang = await _get_lang(user_id)
    locale = get_locale(lang)

    await state.set_state(Settings.morning_time)
    await callback.message.edit_text(
        locale.SETTINGS['morning_custom_prompt'],
        parse_mode="HTML"
    )
    await callback.answer()


@router.message(Settings.morning_time)
async def settings_morning_time_input(message: Message, state: FSMContext):
    """Обробка введеного часу."""
    user_id = message.from_user.id
    lang = await _get_lang(user_id)
    locale = get_locale(lang)

    match = TIME_PATTERN.match(message.text.strip())
    if not match:
        await message.answer(
            locale.SETTINGS['invalid_time'].format(example="07:30")
        )
        return

    hour, minute = int(match.group(1)), int(match.group(2))
    if hour > 23 or minute > 59:
        await message.answer(locale.SETTINGS['invalid_time_value'])
        return

    time_str = f"{hour:02d}:{minute:02d}"

    await queries.upsert_user_settings(user_id, morning_time=time_str)
    await _reschedule_notifications(user_id, message.bot)
    await state.clear()

    settings = await queries.get_user_settings(user_id)
    await message.answer(
        f"{locale.SETTINGS['morning_set'].format(time=time_str)}\n\n{locale.SETTINGS['title']}",
        parse_mode="HTML",
        reply_markup=_get_settings_keyboard(settings, locale)
    )


# ╔════════════════════════════════════════════════════════════════════════════╗
# ║                         ВЕЧІРНІЙ ПІДСУМОК                                    ║
# ╚════════════════════════════════════════════════════════════════════════════╝

@router.callback_query(F.data == "settings:evening")
async def callback_settings_evening(callback: CallbackQuery):
    """Вибір часу вечірнього підсумку."""
    user_id = callback.from_user.id
    lang = await _get_lang(user_id)
    locale = get_locale(lang)

    builder = InlineKeyboardBuilder()

    for time in ["19:00", "20:00", "20:30", "21:00", "21:30", "22:00"]:
        builder.button(text=time, callback_data=f"settings:set_evening:{time}")
    builder.button(text=locale.SETTINGS['evening_other'], callback_data="settings:evening_custom")
    builder.button(text=locale.SETTINGS['evening_off'], callback_data="settings:set_evening:off")
    builder.button(text="◀️", callback_data="settings:back")

    builder.adjust(3, 3, 2, 1)

    await callback.message.edit_text(
        locale.SETTINGS['evening_prompt'],
        parse_mode="HTML",
        reply_markup=builder.as_markup()
    )
    await callback.answer()


@router.callback_query(F.data.startswith("settings:set_evening:"))
async def callback_set_evening(callback: CallbackQuery):
    """Встановити час вечірнього підсумку."""
    value = callback.data.split(":")[-1]
    user_id = callback.from_user.id
    lang = await _get_lang(user_id)
    locale = get_locale(lang)

    new_time = None if value == "off" else value
    await queries.upsert_user_settings(user_id, evening_time=new_time)

    await _reschedule_notifications(user_id, callback.bot)

    label = locale.SETTINGS['disabled'] if value == "off" else value
    await callback.answer(
        locale.SETTINGS['evening_set'].format(time=label),
        show_alert=True
    )

    settings = await queries.get_user_settings(user_id)
    await callback.message.edit_text(
        locale.SETTINGS['title'],
        parse_mode="HTML",
        reply_markup=_get_settings_keyboard(settings, locale)
    )


@router.callback_query(F.data == "settings:evening_custom")
async def callback_evening_custom(callback: CallbackQuery, state: FSMContext):
    """Кастомний час вечірнього підсумку."""
    user_id = callback.from_user.id
    lang = await _get_lang(user_id)
    locale = get_locale(lang)

    await state.set_state(Settings.evening_time)
    await callback.message.edit_text(
        locale.SETTINGS['evening_custom_prompt'],
        parse_mode="HTML"
    )
    await callback.answer()


@router.message(Settings.evening_time)
async def settings_evening_time_input(message: Message, state: FSMContext):
    """Обробка введеного часу."""
    user_id = message.from_user.id
    lang = await _get_lang(user_id)
    locale = get_locale(lang)

    match = TIME_PATTERN.match(message.text.strip())
    if not match:
        await message.answer(
            locale.SETTINGS['invalid_time'].format(example="21:00")
        )
        return

    hour, minute = int(match.group(1)), int(match.group(2))
    if hour > 23 or minute > 59:
        await message.answer(locale.SETTINGS['invalid_time_value'])
        return

    time_str = f"{hour:02d}:{minute:02d}"

    await queries.upsert_user_settings(user_id, evening_time=time_str)
    await _reschedule_notifications(user_id, message.bot)
    await state.clear()

    settings = await queries.get_user_settings(user_id)
    await message.answer(
        f"{locale.SETTINGS['evening_set'].format(time=time_str)}\n\n{locale.SETTINGS['title']}",
        parse_mode="HTML",
        reply_markup=_get_settings_keyboard(settings, locale)
    )


# ╔════════════════════════════════════════════════════════════════════════════╗
# ║                          ЧАСОВИЙ ПОЯС                                       ║
# ╚════════════════════════════════════════════════════════════════════════════╝

@router.callback_query(F.data == "settings:timezone")
async def callback_settings_timezone(callback: CallbackQuery):
    """Вибір часового поясу."""
    user_id = callback.from_user.id
    lang = await _get_lang(user_id)
    locale = get_locale(lang)

    builder = InlineKeyboardBuilder()

    for label, tz in TIMEZONES:
        builder.button(text=label, callback_data=f"settings:set_tz:{tz}")
    builder.button(text="◀️", callback_data="settings:back")

    builder.adjust(1)

    await callback.message.edit_text(
        locale.SETTINGS['timezone_prompt'],
        parse_mode="HTML",
        reply_markup=builder.as_markup()
    )
    await callback.answer()


@router.callback_query(F.data.startswith("settings:set_tz:"))
async def callback_set_timezone(callback: CallbackQuery):
    """Встановити часовий пояс."""
    tz = callback.data.replace("settings:set_tz:", "")
    user_id = callback.from_user.id
    lang = await _get_lang(user_id)
    locale = get_locale(lang)

    await queries.upsert_user_settings(user_id, timezone=tz)
    await _reschedule_notifications(user_id, callback.bot)

    tz_short = tz.split('/')[-1].replace('_', ' ')
    await callback.answer(
        locale.SETTINGS['timezone_set'].format(tz=tz_short),
        show_alert=True
    )

    settings = await queries.get_user_settings(user_id)
    await callback.message.edit_text(
        locale.SETTINGS['title'],
        parse_mode="HTML",
        reply_markup=_get_settings_keyboard(settings, locale)
    )


# ╔════════════════════════════════════════════════════════════════════════════╗
# ║                        ТЕСТ НАГАДУВАНЬ                                       ║
# ╚════════════════════════════════════════════════════════════════════════════╝

@router.callback_query(F.data == "settings:test_notifications")
async def callback_test_notifications(callback: CallbackQuery):
    """Надіслати тестове повідомлення."""
    user_id = callback.from_user.id
    lang = await _get_lang(user_id)
    locale = get_locale(lang)

    from bot.handlers.today import send_morning_review

    try:
        await send_morning_review(user_id, callback.bot)
        await callback.answer(locale.SETTINGS['test_sent'], show_alert=True)
    except Exception as e:
        await callback.answer(
            locale.SETTINGS['test_error'].format(error=str(e)[:100]),
            show_alert=True
        )


# ╔════════════════════════════════════════════════════════════════════════════╗
# ║                     ПЕРЕПЛАНУВАННЯ SCHEDULER                                 ║
# ╚════════════════════════════════════════════════════════════════════════════╝

async def _reschedule_notifications(user_id: int, bot) -> None:
    """
    Перепланувати нагадування після зміни налаштувань.
    Викликає setup_user_jobs з services/scheduler.py.
    """
    try:
        from bot.services.scheduler import setup_user_jobs
        await setup_user_jobs(user_id, bot)
    except ImportError:
        pass
    except Exception:
        pass
