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
from bot.locales import uk
from bot.states.states import Settings


router = Router()

TIME_PATTERN = re.compile(r'^(\d{1,2}):(\d{2})$')

# Доступні часові пояси
TIMEZONES = [
    ("🇩🇪 Берлін (CET)", "Europe/Berlin"),
    ("🇺🇦 Київ (EET)", "Europe/Kyiv"),
    ("🇬🇧 Лондон (GMT)", "Europe/London"),
    ("🇺🇸 Нью-Йорк (EST)", "America/New_York"),
]


# ╔════════════════════════════════════════════════════════════════════════════╗
# ║                          ГОЛОВНЕ МЕНЮ НАЛАШТУВАНЬ                            ║
# ╚════════════════════════════════════════════════════════════════════════════╝

def _get_settings_keyboard(settings: dict) -> InlineKeyboardMarkup:
    """Клавіатура налаштувань з поточними значеннями."""
    builder = InlineKeyboardBuilder()
    
    lang = settings.get('language', 'uk')
    lang_label = {'uk': '🇺🇦 Українська', 'en': '🇬🇧 English'}.get(lang, lang)
    
    morning = settings.get('morning_time') or None
    evening = settings.get('evening_time') or None
    tz = settings.get('timezone', 'Europe/Berlin')
    # Скорочуємо timezone для відображення
    tz_short = tz.split('/')[-1].replace('_', ' ')
    
    builder.button(
        text=f"🌐 Мова: {lang_label}",
        callback_data="settings:language"
    )
    builder.button(
        text=f"🌅 Ранковий огляд: {morning or '🔕 вимкнено'}",
        callback_data="settings:morning"
    )
    builder.button(
        text=f"🌙 Вечірній підсумок: {evening or '🔕 вимкнено'}",
        callback_data="settings:evening"
    )
    builder.button(
        text=f"🕐 Часовий пояс: {tz_short}",
        callback_data="settings:timezone"
    )
    builder.button(
        text="🔔 Тест нагадувань",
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
    
    await message.answer(
        uk.SETTINGS['title'],
        parse_mode="HTML",
        reply_markup=_get_settings_keyboard(settings)
    )


@router.callback_query(F.data == "settings:back")
async def callback_settings_back(callback: CallbackQuery, state: FSMContext):
    """Повернутися до налаштувань."""
    await state.clear()
    user_id = callback.from_user.id
    settings = await queries.get_user_settings(user_id)
    
    await callback.message.edit_text(
        uk.SETTINGS['title'],
        parse_mode="HTML",
        reply_markup=_get_settings_keyboard(settings)
    )
    await callback.answer()


# ╔════════════════════════════════════════════════════════════════════════════╗
# ║                                МОВА                                          ║
# ╚════════════════════════════════════════════════════════════════════════════╝

@router.callback_query(F.data == "settings:language")
async def callback_settings_language(callback: CallbackQuery):
    """Вибір мови."""
    builder = InlineKeyboardBuilder()
    builder.button(text="🇺🇦 Українська", callback_data="settings:set_lang:uk")
    builder.button(text="🇬🇧 English", callback_data="settings:set_lang:en")
    builder.button(text="◀️ Назад", callback_data="settings:back")
    builder.adjust(2, 1)
    
    await callback.message.edit_text(
        "🌐 <b>Оберіть мову / Choose language:</b>",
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
    
    lang_names = {'uk': 'Українська', 'en': 'English'}
    await callback.answer(f"✅ Мову змінено: {lang_names.get(lang, lang)}", show_alert=True)
    
    # Повертаємо до налаштувань
    settings = await queries.get_user_settings(user_id)
    await callback.message.edit_text(
        uk.SETTINGS['title'],
        parse_mode="HTML",
        reply_markup=_get_settings_keyboard(settings)
    )


# ╔════════════════════════════════════════════════════════════════════════════╗
# ║                          РАНКОВИЙ ОГЛЯД                                      ║
# ╚════════════════════════════════════════════════════════════════════════════╝

@router.callback_query(F.data == "settings:morning")
async def callback_settings_morning(callback: CallbackQuery):
    """Вибір часу ранкового огляду."""
    builder = InlineKeyboardBuilder()
    
    for time in ["06:00", "07:00", "07:30", "08:00", "08:30", "09:00"]:
        builder.button(text=time, callback_data=f"settings:set_morning:{time}")
    builder.button(text="✏️ Інший час", callback_data="settings:morning_custom")
    builder.button(text="🔕 Вимкнути", callback_data="settings:set_morning:off")
    builder.button(text="◀️ Назад", callback_data="settings:back")
    
    builder.adjust(3, 3, 2, 1)
    
    await callback.message.edit_text(
        "🌅 <b>Час ранкового огляду:</b>\n\n"
        "<i>Бот надішле підсумок задач і звичок на день.</i>",
        parse_mode="HTML",
        reply_markup=builder.as_markup()
    )
    await callback.answer()


@router.callback_query(F.data.startswith("settings:set_morning:"))
async def callback_set_morning(callback: CallbackQuery):
    """Встановити час ранкового огляду."""
    value = callback.data.split(":")[-1]
    user_id = callback.from_user.id
    
    new_time = None if value == "off" else value
    await queries.upsert_user_settings(user_id, morning_time=new_time)
    
    # Оновити scheduler
    await _reschedule_notifications(user_id, callback.bot)
    
    label = "вимкнено" if value == "off" else value
    await callback.answer(f"✅ Ранковий огляд: {label}", show_alert=True)
    
    settings = await queries.get_user_settings(user_id)
    await callback.message.edit_text(
        uk.SETTINGS['title'],
        parse_mode="HTML",
        reply_markup=_get_settings_keyboard(settings)
    )


@router.callback_query(F.data == "settings:morning_custom")
async def callback_morning_custom(callback: CallbackQuery, state: FSMContext):
    """Кастомний час ранкового огляду."""
    await state.set_state(Settings.morning_time)
    await callback.message.edit_text(
        "🌅 Введіть час ранкового огляду (ГГ:ХХ):",
        parse_mode="HTML"
    )
    await callback.answer()


@router.message(Settings.morning_time)
async def settings_morning_time_input(message: Message, state: FSMContext):
    """Обробка введеного часу."""
    match = TIME_PATTERN.match(message.text.strip())
    if not match:
        await message.answer("❌ Невірний формат. Введіть час як ГГ:ХХ (наприклад, 07:30):")
        return
    
    hour, minute = int(match.group(1)), int(match.group(2))
    if hour > 23 or minute > 59:
        await message.answer("❌ Невірний час. Спробуйте ще:")
        return
    
    time_str = f"{hour:02d}:{minute:02d}"
    user_id = message.from_user.id
    
    await queries.upsert_user_settings(user_id, morning_time=time_str)
    await _reschedule_notifications(user_id, message.bot)
    await state.clear()
    
    settings = await queries.get_user_settings(user_id)
    await message.answer(
        f"✅ Ранковий огляд: {time_str}\n\n{uk.SETTINGS['title']}",
        parse_mode="HTML",
        reply_markup=_get_settings_keyboard(settings)
    )


# ╔════════════════════════════════════════════════════════════════════════════╗
# ║                         ВЕЧІРНІЙ ПІДСУМОК                                    ║
# ╚════════════════════════════════════════════════════════════════════════════╝

@router.callback_query(F.data == "settings:evening")
async def callback_settings_evening(callback: CallbackQuery):
    """Вибір часу вечірнього підсумку."""
    builder = InlineKeyboardBuilder()
    
    for time in ["19:00", "20:00", "20:30", "21:00", "21:30", "22:00"]:
        builder.button(text=time, callback_data=f"settings:set_evening:{time}")
    builder.button(text="✏️ Інший час", callback_data="settings:evening_custom")
    builder.button(text="🔕 Вимкнути", callback_data="settings:set_evening:off")
    builder.button(text="◀️ Назад", callback_data="settings:back")
    
    builder.adjust(3, 3, 2, 1)
    
    await callback.message.edit_text(
        "🌙 <b>Час вечірнього підсумку:</b>\n\n"
        "<i>Бот надішле підсумок виконаних задач і звичок.</i>",
        parse_mode="HTML",
        reply_markup=builder.as_markup()
    )
    await callback.answer()


@router.callback_query(F.data.startswith("settings:set_evening:"))
async def callback_set_evening(callback: CallbackQuery):
    """Встановити час вечірнього підсумку."""
    value = callback.data.split(":")[-1]
    user_id = callback.from_user.id
    
    new_time = None if value == "off" else value
    await queries.upsert_user_settings(user_id, evening_time=new_time)
    
    await _reschedule_notifications(user_id, callback.bot)
    
    label = "вимкнено" if value == "off" else value
    await callback.answer(f"✅ Вечірній підсумок: {label}", show_alert=True)
    
    settings = await queries.get_user_settings(user_id)
    await callback.message.edit_text(
        uk.SETTINGS['title'],
        parse_mode="HTML",
        reply_markup=_get_settings_keyboard(settings)
    )


@router.callback_query(F.data == "settings:evening_custom")
async def callback_evening_custom(callback: CallbackQuery, state: FSMContext):
    """Кастомний час вечірнього підсумку."""
    await state.set_state(Settings.evening_time)
    await callback.message.edit_text(
        "🌙 Введіть час вечірнього підсумку (ГГ:ХХ):",
        parse_mode="HTML"
    )
    await callback.answer()


@router.message(Settings.evening_time)
async def settings_evening_time_input(message: Message, state: FSMContext):
    """Обробка введеного часу."""
    match = TIME_PATTERN.match(message.text.strip())
    if not match:
        await message.answer("❌ Невірний формат. Введіть час як ГГ:ХХ (наприклад, 21:00):")
        return
    
    hour, minute = int(match.group(1)), int(match.group(2))
    if hour > 23 or minute > 59:
        await message.answer("❌ Невірний час. Спробуйте ще:")
        return
    
    time_str = f"{hour:02d}:{minute:02d}"
    user_id = message.from_user.id
    
    await queries.upsert_user_settings(user_id, evening_time=time_str)
    await _reschedule_notifications(user_id, message.bot)
    await state.clear()
    
    settings = await queries.get_user_settings(user_id)
    await message.answer(
        f"✅ Вечірній підсумок: {time_str}\n\n{uk.SETTINGS['title']}",
        parse_mode="HTML",
        reply_markup=_get_settings_keyboard(settings)
    )


# ╔════════════════════════════════════════════════════════════════════════════╗
# ║                          ЧАСОВИЙ ПОЯС                                       ║
# ╚════════════════════════════════════════════════════════════════════════════╝

@router.callback_query(F.data == "settings:timezone")
async def callback_settings_timezone(callback: CallbackQuery):
    """Вибір часового поясу."""
    builder = InlineKeyboardBuilder()
    
    for label, tz in TIMEZONES:
        builder.button(text=label, callback_data=f"settings:set_tz:{tz}")
    builder.button(text="◀️ Назад", callback_data="settings:back")
    
    builder.adjust(1)
    
    await callback.message.edit_text(
        "🕐 <b>Часовий пояс:</b>\n\n"
        "<i>Впливає на час нагадувань.</i>",
        parse_mode="HTML",
        reply_markup=builder.as_markup()
    )
    await callback.answer()


@router.callback_query(F.data.startswith("settings:set_tz:"))
async def callback_set_timezone(callback: CallbackQuery):
    """Встановити часовий пояс."""
    tz = callback.data.replace("settings:set_tz:", "")
    user_id = callback.from_user.id
    
    await queries.upsert_user_settings(user_id, timezone=tz)
    await _reschedule_notifications(user_id, callback.bot)
    
    tz_short = tz.split('/')[-1].replace('_', ' ')
    await callback.answer(f"✅ Часовий пояс: {tz_short}", show_alert=True)
    
    settings = await queries.get_user_settings(user_id)
    await callback.message.edit_text(
        uk.SETTINGS['title'],
        parse_mode="HTML",
        reply_markup=_get_settings_keyboard(settings)
    )


# ╔════════════════════════════════════════════════════════════════════════════╗
# ║                        ТЕСТ НАГАДУВАНЬ                                       ║
# ╚════════════════════════════════════════════════════════════════════════════╝

@router.callback_query(F.data == "settings:test_notifications")
async def callback_test_notifications(callback: CallbackQuery):
    """Надіслати тестове повідомлення."""
    user_id = callback.from_user.id
    
    from bot.handlers.today import send_morning_review
    
    try:
        await send_morning_review(user_id, callback.bot)
        await callback.answer("✅ Тестове повідомлення надіслано!", show_alert=True)
    except Exception as e:
        await callback.answer(f"❌ Помилка: {str(e)[:100]}", show_alert=True)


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
        # Scheduler ще не підключений — нічого страшного
        pass
    except Exception:
        pass
