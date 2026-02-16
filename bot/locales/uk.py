"""
Українська локалізація.
LifeHub Bot v4.0
"""

# ═══════════════════════════════════════════════════════════════════════════════
#                              ЗАГАЛЬНЕ
# ═══════════════════════════════════════════════════════════════════════════════

WELCOME = """
👋 <b>Привіт!</b>

Я <b>LifeHub Bot</b> — твій персональний помічник для:

📋 Управління задачами та цілями
✅ Трекінгу звичок
📚 Бібліотеки книг
🇩🇪 Вивчення мов

Використовуй меню нижче 👇
"""

HELP = """
📖 <b>Команди бота</b>

<b>Загальне:</b>
/start — Привітання
/help — Ця довідка
/today — Dashboard на сьогодні
/settings — Налаштування

<b>Задачі:</b>
/tasks — Задачі на сьогодні
/inbox — Необроблені (GTD)
/task_add — Додати задачу

<b>Цілі:</b>
/goals — Список цілей
/goal_add — Додати ціль
/habits — Звички на сьогодні
/habit_add — Додати звичку

<b>Огляд дня:</b>
/morning — Ранковий огляд
/evening — Вечірній підсумок

<b>Книги (скоро):</b>
/books — Бібліотека
/book_add — Додати книгу
"""

CANCELLED = "❌ Скасовано."
LANGUAGE_CHANGED = "✅ Мову змінено на українську!"

# ═══════════════════════════════════════════════════════════════════════════════
#                              TODAY DASHBOARD
# ═══════════════════════════════════════════════════════════════════════════════

TODAY = {
    'title': "📅 <b>Сьогодні — {weekday}, {date}</b>",
    'header': "📅 <b>СЬОГОДНІ</b> — {weekday}, {date}",
    'weekdays': ['Понеділок', 'Вівторок', 'Середа', 'Четвер', "П'ятниця", 'Субота', 'Неділя'],
    'weekdays_short': ['Пн', 'Вт', 'Ср', 'Чт', 'Пт', 'Сб', 'Нд'],
    'empty': "📭 На сьогодні нічого не заплановано.\n\nДодай задачу або звичку!",
    'progress': "📊 Прогрес: {done}/{total} ({percent}%)",
    'section_tasks': "📋 <b>Задачі</b>",
    'section_habits': "✅ <b>Звички</b>",
    'section_schedule': "🕐 <b>Розклад</b>",
    'goals_header': "🎯 <b>Цілі:</b>",
    'no_time': "── без часу ──",

    # Grouped view headers
    'group_fixed': "🏫 <b>ФІКСОВАНИЙ ЧАС:</b>",
    'group_tasks': "📋 <b>ЗАДАЧІ:</b>",
    'group_recurring': "🔄 <b>ПОВТОРЮВАНІ:</b>",
    'group_habits': "✅ <b>ЗВИЧКИ:</b>",

    # Callback answers
    'refreshed': "🔄 Оновлено",
    'error': "❌ Помилка",
    'not_found': "❌ Не знайдено",
    'undone': "↩️ Скасовано",
    'returned': "↩️ Повернуто",
    'start_day': "💪 Гарного дня! Починай з найважливішого!",
    'snooze': "⏰ Нагадаю через {minutes} хвилин!",
    'snooze_no_scheduler': "⏰ Нагадаю через {minutes} хвилин...\n<i>(scheduler не підключений)</i>",
    'snooze_error': "⏰ Помилка: {error}",
    'in_development': "📝 В розробці...",
    'plan_tomorrow': "📅 В розробці...",
    'and_more': "  ... та ще {count}",
    'good_day': "💪 Гарного продуктивного дня!",

    # Stats
    'stats_title': "🔄 <b>{title}</b>",
    'stats_header': "📊 <b>Статистика:</b>",
    'stats_total': "• Всього: {total} разів",
    'stats_done': "• Виконано: {done}",
    'stats_skipped': "• Пропущено: {skipped}",
    'stats_rate': "• Успішність: {rate}%",

    # Morning review
    'morning_greeting': "🌅 <b>Доброго ранку!</b> Ось твій {weekday}:\n\n",
    'morning_tasks': "📋 <b>Задачі ({count}):</b>",
    'morning_recurring': "🔄 <b>Recurring ({count}):</b>",
    'morning_habits': "✅ <b>Звички ({count}):</b>",

    # Evening summary
    'evening_header': "🌙 <b>Підсумок дня:</b>\n\n",
    'evening_tasks': "📋 <b>Задачі:</b> {done}/{total}",
    'evening_habits': "✅ <b>Звички:</b> {done}/{total}",
    'evening_streak': " — 🔥{streak} днів!",
    'evening_streak_lost': " — серія втрачена 😢",

    # Reminders
    'reminder_title': "🔔 <b>Нагадування</b>",
    'reminder_habit_prompt': "<i>Час виконати звичку!</i>",
    'reminder_task_prompt': "<i>Час виконати задачу!</i>",
    'reminder_duration': "⏱ Тривалість: {duration} хв",
    'reminder_done': "✅ Виконано",
    'reminder_skip': "⏭ Пропустити",
    'reminder_snooze_15': "⏰ +15 хв",
    'reminder_snooze_30': "⏰ +30 хв",
    'reminder_details': "👁 Деталі",
}

# ═══════════════════════════════════════════════════════════════════════════════
#                                ЗАДАЧІ
# ═══════════════════════════════════════════════════════════════════════════════

TASKS = {
    'title_today': "📋 <b>Задачі на сьогодні</b>",
    'title_inbox': "📥 <b>Inbox</b> (необроблені)",
    'title_all': "📋 <b>Всі задачі</b>",
    
    'empty': "📭 Задач немає. Додай першу!",
    'empty_inbox': "📭 Inbox порожній. Всі задачі сплановані!",
    
    'completed_count': "✅ Виконано: {done}/{total}",
    
    # View
    'view_title': "📝 <b>{title}</b>",
    'view_priority': "🎯 Пріоритет: {priority}",
    'view_deadline': "📅 Дедлайн: {deadline}",
    'view_time': "⏰ Час: {time}",
    'view_goal': "📁 Проєкт: {goal}",
    'view_recurring': "🔄 Повторення: {recurring}",
    'view_created': "📆 Створено: {date}",
    
    # Створення
    'create_title': "📝 <b>Нова задача</b>\n\nЩо потрібно зробити?",
    'create_priority': "🎯 Який пріоритет?",
    'create_deadline': "📅 Коли дедлайн?",
    'create_deadline_custom': "📅 Введи дату (ДД.ММ або ДД.ММ.РРРР):",
    'create_time': "⏰ Час виконання? (опціонально)",
    'create_time_custom': "⏰ Введи час (ГГ:ХХ):",
    'create_goal': "🔗 Прив'язати до проєкту?",
    'create_recurring': "🔄 Повторювана задача?",
    'create_recurring_days': "📅 В які дні? (обери та натисни Готово)",
    
    'create_confirm': """
✅ <b>Задачу створено!</b>

📝 {title}
🎯 Пріоритет: {priority}
📅 Дедлайн: {deadline}
⏰ Час: {time}
📁 Проєкт: {goal}
🔄 Повторення: {recurring}
""",
    
    # Редагування
    'edit_title': "✏️ <b>Редагування задачі</b>\n\n📝 {title}",
    'edit_select_field': "\nОберіть поле для редагування:",
    'edit_field_title': "📝 Назва",
    'edit_field_priority': "🎯 Пріоритет",
    'edit_field_deadline': "📅 Дедлайн",
    'edit_field_time': "⏰ Час",
    'edit_field_goal': "📁 Проєкт",
    'edit_new_title': "📝 Введіть нову назву:",
    'edit_new_deadline': "📅 Введіть нову дату (ДД.ММ або ДД.ММ.РРРР):",
    'edit_new_time': "⏰ Введіть новий час (ГГ:ХХ):",
    'edit_saved': "✅ Зміни збережено!",
    'edit_select_priority': "🎯 Оберіть новий пріоритет:",
    'edit_select_deadline': "📅 Оберіть новий дедлайн:",
    'edit_select_time': "⏰ Оберіть новий час:",
    'edit_select_goal': "📁 Оберіть проєкт:",
    
    # Дії
    'marked_done': "✅ «{title}» виконано!",
    'deleted': "🗑 Задачу видалено.",
    'not_found': "❌ Задачу не знайдено.",
    
    # Пріоритети для відображення
    'priority_urgent': "🔴 Терміново",
    'priority_high': "🟠 Високий",
    'priority_medium': "🟡 Середній",
    'priority_low': "🟢 Низький",
    'priority_none': "⚪ Не встановлено",
}

# ═══════════════════════════════════════════════════════════════════════════════
#                                 ЦІЛІ
# ═══════════════════════════════════════════════════════════════════════════════

GOALS = {
    'title_all': "🎯 <b>Мої цілі</b>",
    'title_by_type': "🎯 <b>{type_name}</b>",
    'empty': "📭 Цілей немає. Додай першу!",
    'empty_type': "📭 Цілей цього типу немає.",
    
    # Типи
    'type_project': "📁 Проєкт",
    'type_habit': "✅ Ціль-Звичка",
    'type_target': "🎯 Ціль",
    'type_metric': "📊 Метрика",
    
    # Перегляд
    'view_title': "{emoji} <b>{title}</b>",
    'view_description': "📝 {description}",
    'view_progress': "📊 Прогрес: {progress}%",
    'view_deadline': "📅 Дедлайн: {deadline}",
    'view_target': "🎯 Ціль: {current}/{target} {unit}",
    'view_range': "📊 Діапазон: {min}-{max} {unit}",
    'view_tags': "🏷 Теги: {tags}",
    'view_parent': "📁 Батьківська: {parent}",
    'view_children': "📦 Підцілі: {count}",
    'view_tasks': "📋 Задачі: {done}/{total}",
    
    # Створення
    'create_title': "🎯 <b>Нова ціль</b>\n\nЩо хочеш досягти?",
    'create_type': "📊 Як будемо відстежувати прогрес?",
    'create_type_project': "📁 Проєкт\n<i>Авто-прогрес від підзадач</i>",
    'create_type_habit': "✅ Ціль-Звичка\n<i>Пов'язана з трекером звичок</i>",
    'create_type_target': "🎯 Ціль\n<i>Досягти конкретного числа</i>",
    'create_type_metric': "📊 Метрика\n<i>Тримати значення в діапазоні</i>",
    'create_description': "📝 Додай опис (опціонально):\n\n<i>Надішли '-' щоб пропустити</i>",
    'create_parent': "🔗 Прив'язати до проєкту?",
    'create_deadline': "📅 Коли дедлайн?",
    'create_tags': "🏷 Обери теги (опціонально):",
    
    # Для Target
    'create_target_value': "🎯 Яке цільове значення?\n\nНаприклад: 24 (книги), 100 (км), 10000 (€)",
    'create_unit': "📏 Одиниця виміру?\n\nНаприклад: книг, км, €, годин",
    
    # Для Metric
    'create_target_range': "📊 Який цільовий діапазон?\n\nВведи як МІН-МАКС (наприклад: 73-77)",
    
    'create_confirm': """
✅ <b>Ціль створено!</b>

{type_emoji} {title}
📊 Тип: {goal_type}
📁 Батьківська: {parent}
📅 Дедлайн: {deadline}
🏷 Теги: {tags}
""",
    
    # Редагування
    'edit_title': "✏️ <b>Редагування цілі</b>\n\n{emoji} {title}",
    'edit_select_field': "\nОберіть поле для редагування:",
    'edit_field_title': "📝 Назва",
    'edit_field_description': "📄 Опис",
    'edit_field_deadline': "📅 Дедлайн",
    'edit_field_target': "🎯 Цільове значення",
    'edit_field_range': "📊 Діапазон",
    'edit_field_unit': "📏 Одиниця",
    'edit_field_tags': "🏷 Теги",
    'edit_new_title': "📝 Введіть нову назву:",
    'edit_new_description': "📄 Введіть новий опис:\n\n<i>Надішли '-' щоб очистити</i>",
    'edit_new_deadline': "📅 Введіть нову дату (ДД.ММ або ДД.ММ.РРРР):",
    'edit_new_target': "🎯 Введіть нове цільове значення:",
    'edit_new_range': "📊 Введіть новий діапазон (МІН-МАКС):",
    'edit_new_unit': "📏 Введіть нову одиницю:",
    'edit_saved': "✅ Зміни збережено!",
    
    # Фільтри
    'filter_active': "📋 Активні",
    'filter_completed': "✅ Завершені",
    'filter_all': "📊 Всі",
    
    # Записи для Target/Metric
    'entry_prompt': "📊 Введи значення:",
    'entry_added': "✅ Запис додано!\n\nПрогрес: {current}/{target} ({progress}%)",
    'entry_metric_added': "✅ Запис додано!\n\nПоточне: {value} {unit}\nЦільовий діапазон: {min}-{max}",
    
    # Темп
    'pace_on_track': "📈 В темпі! Так тримати!",
    'pace_behind': "⚠️ Трохи відстаєш від графіку",
    'pace_ahead': "🚀 Випереджаєш графік!",
    
    # Дії
    'marked_complete': "✅ Ціль завершена!",
    'marked_active': "📋 Ціль відновлена!",
    'deleted': "🗑 Ціль видалено.",
    'not_found': "❌ Ціль не знайдено.",
}

# ═══════════════════════════════════════════════════════════════════════════════
#                                ЗВИЧКИ
# ═══════════════════════════════════════════════════════════════════════════════

HABITS = {
    'title_today': "✅ <b>Звички на сьогодні</b>",
    'title_all': "✅ <b>Всі звички</b>",
    'empty': "📭 Звичок немає. Додай першу!",
    'empty_today': "📭 На сьогодні звичок немає.",
    
    # Перегляд
    'view_title': "✅ <b>{title}</b>",
    'view_frequency': "📅 Частота: {frequency}",
    'view_time': "⏰ Час: {time}",
    'view_duration': "⏱ Тривалість: {duration} хв",
    'view_streak': "🔥 Поточна серія: {streak} днів",
    'view_longest': "🏆 Найдовша серія: {longest} днів",
    'view_parent': "📁 Проєкт: {parent}",
    'view_total': "📈 Всього виконань: {total}",
    
    # Частота для відображення
    'freq_daily': "Щодня",
    'freq_weekdays': "По буднях (Пн-Пт)",
    'freq_weekends': "Вихідні (Сб-Нд)",
    'freq_custom': "{days}",
    
    # Створення
    'create_title': "✅ <b>Нова звичка</b>\n\nЯку звичку хочеш сформувати?",
    'create_frequency': "📅 Як часто?",
    'create_days': "📅 В які дні?\n\n<i>Обери та натисни Готово</i>",
    'create_time': "⏰ Час нагадування?",
    'create_time_custom': "⏰ Введи час (ГГ:ХХ):",
    'create_duration': "⏱ Тривалість у хвилинах?\n\n<i>Надішли '-' щоб пропустити</i>",
    'create_parent': "🔗 Прив'язати до проєкту?",
    
    'create_confirm': """
✅ <b>Звичку створено!</b>

✅ {title}
📅 Частота: {frequency}
⏰ Час: {time}
⏱ Тривалість: {duration}
📁 Проєкт: {parent}
""",
    
    # Редагування
    'edit_title': "✏️ <b>Редагування звички</b>\n\n✅ {title}",
    'edit_select_field': "\nОберіть поле для редагування:",
    'edit_field_title': "📝 Назва",
    'edit_field_frequency': "📅 Частота",
    'edit_field_time': "⏰ Час",
    'edit_field_duration': "⏱ Тривалість",
    'edit_field_parent': "📁 Проєкт",
    'edit_new_title': "📝 Введіть нову назву:",
    'edit_new_time': "⏰ Введіть новий час (ГГ:ХХ):",
    'edit_new_duration': "⏱ Введіть нову тривалість (хвилини):",
    'edit_saved': "✅ Зміни збережено!",
    'edit_select_frequency': "📅 Оберіть нову частоту:",
    'edit_select_days': "📅 Оберіть дні:",
    
    # Дії
    'marked_done': "✅ «{title}» виконано!\n\n🔥 Серія: {streak} днів",
    'marked_skip': "⏭ «{title}» пропущено\n\n<i>Серія збережена</i>",
    'deleted': "🗑 Звичку видалено.",
    'not_found': "❌ Звичку не знайдено.",
    
    # Статистика
    'stats_title': "📊 <b>Статистика: {title}</b>",
    'stats_current_streak': "🔥 Поточна серія: <b>{streak}</b> днів",
    'stats_longest_streak': "🏆 Найдовша серія: <b>{longest}</b> днів",
    'stats_month': "📅 Цього місяця: {done}/{total} ({rate}%)",
    'stats_total': "📈 Всього виконань: {total}",
    'stats_template': """
📊 <b>Статистика: {title}</b>

🔥 Поточна серія: <b>{current_streak}</b> днів
🏆 Найдовша серія: <b>{longest_streak}</b> днів

📅 Цього місяця: {month_done}/{month_total} ({month_rate}%)
📈 Всього виконань: {total_done}
""",
}

# ═══════════════════════════════════════════════════════════════════════════════
#                           ПОВТОРЮВАНІ ЗАДАЧІ
# ═══════════════════════════════════════════════════════════════════════════════

RECURRING = {
    'title': "🔄 <b>Повторювані задачі</b>",
    'empty': "📭 Повторюваних задач немає.",
    
    # Перегляд
    'view_recurrence': "📅 Повторення: {recurrence}",
    'view_time': "⏰ Час: {start} - {end}",
    'view_fixed': "📌 Фіксований час: {is_fixed}",
    
    # Створення
    'create_title': "🔄 <b>Нова повторювана задача</b>\n\nЩо це за подія?",
    'create_recurrence': "📅 Як часто повторюється?",
    'create_days': "📅 В які дні?",
    'create_time_start': "⏰ Час початку (ГГ:ХХ):",
    'create_time_end': "⏰ Час завершення (ГГ:ХХ або пропустити):",
    'create_is_fixed': "📌 Фіксований час?\n\n<i>Фіксований = не зсувається автоматично (школа, робота)</i>",
    
    'create_confirm': """
✅ <b>Повторювану задачу створено!</b>

🔄 {title}
📅 Повторення: {recurrence}
⏰ Час: {time_start} - {time_end}
📌 Фіксований: {is_fixed}
""",
    
    # Дії
    'marked_done': "✅ «{title}» виконано! [#{occurrence_number}]",
    'marked_skip': "⏭ «{title}» пропущено",
}

# ═══════════════════════════════════════════════════════════════════════════════
#                              КНОПКИ
# ═══════════════════════════════════════════════════════════════════════════════

BUTTONS = {
    'cancel': "❌ Скасувати",
    'skip': "⏭ Пропустити",
    'back': "◀️ Назад",
    'done': "✅ Готово",
    'add': "➕ Додати",
    'edit': "✏️ Редагувати",
    'delete': "🗑 Видалити",
    'refresh': "🔄 Оновити",
    'confirm': "✅ Підтвердити",
    'yes': "✅ Так",
    'no': "❌ Ні",
    'clear': "🧹 Очистити",
    'none': "⏭ Немає",
    'reply_yes': "Так",
    'reply_no': "Ні",
    'input_placeholder': "Обери дію...",
    
    # Навігація
    'nav_today': "📅 Сьогодні",
    'nav_tasks': "📋 Задачі",
    'nav_goals': "🎯 Цілі",
    'nav_habits': "✅ Звички",
    'nav_books': "📚 Книги",
    'nav_settings': "⚙️ Налаштування",
    
    # Пріоритети
    'priority_urgent': "🔴 Терміново",
    'priority_high': "🟠 Високий",
    'priority_medium': "🟡 Середній",
    'priority_low': "🟢 Низький",
    
    # Дедлайни
    'deadline_today': "📅 Сьогодні",
    'deadline_tomorrow': "📅 Завтра",
    'deadline_week': "📅 Цей тиждень",
    'deadline_month': "📅 Цей місяць",
    'deadline_quarter': "📅 Квартал",
    'deadline_year': "📅 Рік",
    'deadline_custom': "📅 Ввести дату",
    'deadline_none': "⏭ Без дедлайну",
    
    # Час
    'time_morning': "🌅 08:00",
    'time_noon': "☀️ 12:00",
    'time_evening': "🌆 18:00",
    'time_night': "🌙 21:00",
    'time_custom': "⏰ Ввести час",
    'time_none': "⏭ Без часу",
    
    # Частота
    'freq_daily': "📅 Щодня",
    'freq_weekdays': "📅 По буднях",
    'freq_weekends': "📅 Вихідні",
    'freq_custom': "📅 Обрати дні",
    
    # Повторення
    'recurring_daily': "📅 Щодня",
    'recurring_weekdays': "📅 По буднях",
    'recurring_custom': "📅 Обрати дні",
    'recurring_none': "⏭ Не повторювати",
    
    # Дні
    'day_mon': "Пн",
    'day_tue': "Вт",
    'day_wed': "Ср",
    'day_thu': "Чт",
    'day_fri': "Пт",
    'day_sat': "Сб",
    'day_sun': "Нд",
}

# ═══════════════════════════════════════════════════════════════════════════════
#                              ДОМЕНИ
# ═══════════════════════════════════════════════════════════════════════════════

DOMAINS = {
    'health': "🏃 Здоров'я",
    'learning': "📚 Навчання",
    'career': "💼 Кар'єра",
    'finance': "💰 Фінанси",
    'relationships': "👥 Стосунки",
    'growth': "🌱 Розвиток",
    'home': "🏠 Дім",
    'custom': "➕ Інше",
}

# ═══════════════════════════════════════════════════════════════════════════════
#                              ПОМИЛКИ
# ═══════════════════════════════════════════════════════════════════════════════

ERRORS = {
    'general': "❌ Сталася помилка. Спробуй ще раз.",
    'not_found': "❌ Не знайдено.",
    'invalid_input': "❌ Невірний ввід. Спробуй ще раз.",
    'invalid_date': "❌ Невірний формат дати. Використовуй ДД.ММ або ДД.ММ.РРРР",
    'invalid_time': "❌ Невірний формат часу. Використовуй ГГ:ХХ",
    'invalid_number': "❌ Введи число.",
    'invalid_range': "❌ Невірний формат діапазону. Використовуй МІН-МАКС (наприклад: 70-80)",
    'past_date': "❌ Дата не може бути в минулому.",
    'empty_title': "❌ Назва не може бути порожньою.",
}

# ═══════════════════════════════════════════════════════════════════════════════
#                              НАЛАШТУВАННЯ
# ═══════════════════════════════════════════════════════════════════════════════

SETTINGS = {
    'title': "⚙️ <b>Налаштування</b>",
    'language': "🌐 Мова",
    'language_current': "Поточна: {lang}",
    'timezone': "🕐 Часовий пояс",
    'timezone_current': "Поточний: {tz}",
    'morning_time': "🌅 Ранковий огляд",
    'morning_time_current': "Поточний: {time}",
    'evening_time': "🌙 Вечірній підсумок",
    'evening_time_current': "Поточний: {time}",
    'notifications': "🔔 Сповіщення",
    'notifications_on': "Увімкнені",
    'notifications_off': "Вимкнені",
    'saved': "✅ Налаштування збережено!",

    # Keyboard labels
    'btn_language': "🌐 Мова: {label}",
    'btn_morning': "🌅 Ранковий огляд: {time}",
    'btn_evening': "🌙 Вечірній підсумок: {time}",
    'btn_timezone': "🕐 Часовий пояс: {tz}",
    'btn_test': "🔔 Тест нагадувань",
    'disabled': "🔕 вимкнено",

    # Language selection
    'choose_language': "🌐 <b>Оберіть мову / Choose language:</b>",
    'language_changed': "✅ Мову змінено: {lang}",

    # Morning
    'morning_prompt': "🌅 <b>Час ранкового огляду:</b>\n\n<i>Бот надішле підсумок задач і звичок на день.</i>",
    'morning_custom_prompt': "🌅 Введіть час ранкового огляду (ГГ:ХХ):",
    'morning_other': "✏️ Інший час",
    'morning_off': "🔕 Вимкнути",
    'morning_set': "✅ Ранковий огляд: {time}",

    # Evening
    'evening_prompt': "🌙 <b>Час вечірнього підсумку:</b>\n\n<i>Бот надішле підсумок виконаних задач і звичок.</i>",
    'evening_custom_prompt': "🌙 Введіть час вечірнього підсумку (ГГ:ХХ):",
    'evening_other': "✏️ Інший час",
    'evening_off': "🔕 Вимкнути",
    'evening_set': "✅ Вечірній підсумок: {time}",

    # Timezone
    'timezone_prompt': "🕐 <b>Часовий пояс:</b>\n\n<i>Впливає на час нагадувань.</i>",
    'timezone_set': "✅ Часовий пояс: {tz}",

    # Test
    'test_sent': "✅ Тестове повідомлення надіслано!",
    'test_error': "❌ Помилка: {error}",

    # Errors
    'invalid_time': "❌ Невірний формат. Введіть час як ГГ:ХХ (наприклад, {example}):",
    'invalid_time_value': "❌ Невірний час. Спробуйте ще:",
}

# ═══════════════════════════════════════════════════════════════════════════════
#                              COMMON
# ═══════════════════════════════════════════════════════════════════════════════

COMMON = {
    'main_menu': "🏠 <b>Головне меню</b>",
    'books_stub': "📚 <b>Книги</b>\n\n<i>В розробці...</i>",
    'no_active_action': "Немає активної дії для скасування.",
    'language_changed': "✅ Мову змінено на: {lang}",
}

# ═══════════════════════════════════════════════════════════════════════════════
#                              МОТИВАЦІЯ
# ═══════════════════════════════════════════════════════════════════════════════

MOTIVATION = {
    'streak_lost': "😢 Серія втрачена. Але кожен майстер колись був новачком. Почни знову!",
    'streak_milestone_7': "🎉 7 днів! Перший тиждень позаду!",
    'streak_milestone_14': "💪 14 днів! Два тижні стабільності!",
    'streak_milestone_30': "🏆 30 днів! Місяць дисципліни!",
    'streak_milestone_60': "⭐ 60 днів! Два місяці сили!",
    'streak_milestone_90': "🌟 90 днів! Три місяці! Тебе не зупинити!",
    'streak_milestone_100': "💎 100 днів! Клуб сотні!",
    'streak_milestone_365': "👑 365 днів! Один рік! Ти легенда!",
    'all_done_today': "🌟 Все виконано на сьогодні! Ти чудовий!",
    'good_progress': "💪 Чудовий прогрес! Так тримати!",
    'almost_there': "🔥 Майже готово! Ще трішки!",
}

# ═══════════════════════════════════════════════════════════════════════════════
#                              МЕНЮ
# ═══════════════════════════════════════════════════════════════════════════════

MENU = {
    'main': "🏠 Головне меню",
    'tasks': "📋 Задачі",
    'goals': "🎯 Цілі",
    'habits': "✅ Звички",
    'books': "📚 Книги",
    'words': "🇩🇪 Словник",
    'stats': "📊 Статистика",
    'today': "📅 Сьогодні",
    'settings': "⚙️ Налаштування",
    'back': "◀️ Назад",
    'back_menu': "◀️ До меню",
    'yes': "✅ Так",
    'no': "❌ Ні",
}
