"""
English localization.
LifeHub Bot v4.0
"""

# ═══════════════════════════════════════════════════════════════════════════════
#                              GENERAL
# ═══════════════════════════════════════════════════════════════════════════════

WELCOME = """
👋 <b>Hello!</b>

I'm <b>LifeHub Bot</b> — your personal assistant for:

📋 Task and goal management
✅ Habit tracking
📚 Book library
🇩🇪 Language learning

Use the menu below 👇
"""

HELP = """
📖 <b>Bot Commands</b>

<b>General:</b>
/start — Welcome message
/help — This help
/today — Today's dashboard
/language — Change language

<b>Tasks:</b>
/tasks — Today's tasks
/inbox — Unprocessed (GTD)
/task_add — Add task

<b>Goals:</b>
/goals — Goals list
/goal_add — Add goal
/habits — Today's habits
/habit_add — Add habit

<b>Books (coming soon):</b>
/books — Library
/book_add — Add book
"""

CANCELLED = "❌ Cancelled."
LANGUAGE_CHANGED = "✅ Language changed to English!"

# ═══════════════════════════════════════════════════════════════════════════════
#                              TODAY DASHBOARD
# ═══════════════════════════════════════════════════════════════════════════════

TODAY = {
    'title': "📅 <b>Today — {weekday}, {date}</b>",
    'header': "📅 <b>TODAY</b> — {weekday}, {date}",
    'weekdays': ['Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday', 'Saturday', 'Sunday'],
    'weekdays_short': ['Mon', 'Tue', 'Wed', 'Thu', 'Fri', 'Sat', 'Sun'],
    'empty': "📭 Nothing planned for today.\n\nAdd a task or habit!",
    'progress': "📊 Progress: {done}/{total} ({percent}%)",
    'section_tasks': "📋 <b>Tasks</b>",
    'section_habits': "✅ <b>Habits</b>",
    'section_schedule': "🕐 <b>Schedule</b>",
    'goals_header': "🎯 <b>Goals:</b>",
    'no_time': "── no time ──",

    # Grouped view headers
    'group_fixed': "🏫 <b>FIXED TIME:</b>",
    'group_tasks': "📋 <b>TASKS:</b>",
    'group_recurring': "🔄 <b>RECURRING:</b>",
    'group_habits': "✅ <b>HABITS:</b>",

    # Callback answers
    'refreshed': "🔄 Refreshed",
    'error': "❌ Error",
    'not_found': "❌ Not found",
    'undone': "↩️ Undone",
    'returned': "↩️ Returned",
    'start_day': "💪 Have a great day! Start with the most important!",
    'snooze': "⏰ I'll remind you in {minutes} minutes!",
    'snooze_no_scheduler': "⏰ I'll remind you in {minutes} minutes...\n<i>(scheduler not connected)</i>",
    'snooze_error': "⏰ Error: {error}",
    'in_development': "📝 Coming soon...",
    'plan_tomorrow': "📅 Coming soon...",
    'and_more': "  ... and {count} more",
    'good_day': "💪 Have a productive day!",

    # Stats
    'stats_title': "🔄 <b>{title}</b>",
    'stats_header': "📊 <b>Statistics:</b>",
    'stats_total': "• Total: {total} times",
    'stats_done': "• Completed: {done}",
    'stats_skipped': "• Skipped: {skipped}",
    'stats_rate': "• Success rate: {rate}%",

    # Morning review
    'morning_greeting': "🌅 <b>Good morning!</b> Here's your {weekday}:\n\n",
    'morning_tasks': "📋 <b>Tasks ({count}):</b>",
    'morning_recurring': "🔄 <b>Recurring ({count}):</b>",
    'morning_habits': "✅ <b>Habits ({count}):</b>",

    # Evening summary
    'evening_header': "🌙 <b>Day summary:</b>\n\n",
    'evening_tasks': "📋 <b>Tasks:</b> {done}/{total}",
    'evening_habits': "✅ <b>Habits:</b> {done}/{total}",
    'evening_streak': " — 🔥{streak} days!",
    'evening_streak_lost': " — streak lost 😢",

    # Reminders
    'reminder_title': "🔔 <b>Reminder</b>",
    'reminder_habit_prompt': "<i>Time to do your habit!</i>",
    'reminder_task_prompt': "<i>Time to do your task!</i>",
    'reminder_duration': "⏱ Duration: {duration} min",
    'reminder_done': "✅ Done",
    'reminder_skip': "⏭ Skip",
    'reminder_snooze_15': "⏰ +15 min",
    'reminder_snooze_30': "⏰ +30 min",
    'reminder_details': "👁 Details",
}

# ═══════════════════════════════════════════════════════════════════════════════
#                                TASKS
# ═══════════════════════════════════════════════════════════════════════════════

TASKS = {
    'title_today': "📋 <b>Today's Tasks</b>",
    'title_inbox': "📥 <b>Inbox</b> (unprocessed)",
    'title_all': "📋 <b>All Tasks</b>",
    
    'empty': "📭 No tasks. Add your first one!",
    'empty_inbox': "📭 Inbox is empty. All tasks are processed!",
    
    'completed_count': "✅ Completed: {done}/{total}",
    
    # View
    'view_title': "📝 <b>{title}</b>",
    'view_priority': "🎯 Priority: {priority}",
    'view_deadline': "📅 Deadline: {deadline}",
    'view_time': "⏰ Time: {time}",
    'view_goal': "📁 Project: {goal}",
    'view_recurring': "🔄 Recurring: {recurring}",
    'view_created': "📆 Created: {date}",
    
    # Creation
    'create_title': "📝 <b>New Task</b>\n\nWhat needs to be done?",
    'create_priority': "🎯 What priority?",
    'create_deadline': "📅 When is the deadline?",
    'create_deadline_custom': "📅 Enter date (DD.MM or DD.MM.YYYY):",
    'create_time': "⏰ Execution time? (optional)",
    'create_time_custom': "⏰ Enter time (HH:MM):",
    'create_goal': "🔗 Link to project?",
    'create_recurring': "🔄 Recurring task?",
    'create_recurring_days': "📅 Which days? (select and press Done)",
    
    'create_confirm': """
✅ <b>Task created!</b>

📝 {title}
🎯 Priority: {priority}
📅 Deadline: {deadline}
⏰ Time: {time}
📁 Project: {goal}
🔄 Recurring: {recurring}
""",
    
    # Edit
    'edit_title': "✏️ <b>Edit Task</b>\n\n📝 {title}",
    'edit_select_field': "\nSelect field to edit:",
    'edit_field_title': "📝 Title",
    'edit_field_priority': "🎯 Priority",
    'edit_field_deadline': "📅 Deadline",
    'edit_field_time': "⏰ Time",
    'edit_field_goal': "📁 Project",
    'edit_new_title': "📝 Enter new title:",
    'edit_new_deadline': "📅 Enter new date (DD.MM or DD.MM.YYYY):",
    'edit_new_time': "⏰ Enter new time (HH:MM):",
    'edit_saved': "✅ Changes saved!",
    'edit_select_priority': "🎯 Select new priority:",
    'edit_select_deadline': "📅 Select new deadline:",
    'edit_select_time': "⏰ Select new time:",
    'edit_select_goal': "📁 Select project:",
    
    # Actions
    'marked_done': "✅ «{title}» completed!",
    'deleted': "🗑 Task deleted.",
    'not_found': "❌ Task not found.",
    
    # Priorities display
    'priority_urgent': "🔴 Urgent",
    'priority_high': "🟠 High",
    'priority_medium': "🟡 Medium",
    'priority_low': "🟢 Low",
    'priority_none': "⚪ Not set",
}

# ═══════════════════════════════════════════════════════════════════════════════
#                                 GOALS
# ═══════════════════════════════════════════════════════════════════════════════

GOALS = {
    'title_all': "🎯 <b>My Goals</b>",
    'title_by_type': "🎯 <b>{type_name}</b>",
    'empty': "📭 No goals. Add your first one!",
    'empty_type': "📭 No goals of this type.",
    
    # Types
    'type_project': "📁 Project",
    'type_habit': "✅ Habit-Goal",
    'type_target': "🎯 Target",
    'type_metric': "📊 Metric",
    
    # View
    'view_title': "{emoji} <b>{title}</b>",
    'view_description': "📝 {description}",
    'view_progress': "📊 Progress: {progress}%",
    'view_deadline': "📅 Deadline: {deadline}",
    'view_target': "🎯 Target: {current}/{target} {unit}",
    'view_range': "📊 Range: {min}-{max} {unit}",
    'view_tags': "🏷 Tags: {tags}",
    'view_parent': "📁 Parent: {parent}",
    'view_children': "📦 Subgoals: {count}",
    'view_tasks': "📋 Tasks: {done}/{total}",
    
    # Creation
    'create_title': "🎯 <b>New Goal</b>\n\nWhat do you want to achieve?",
    'create_type': "📊 How will we track progress?",
    'create_type_project': "📁 Project\n<i>Auto-progress from subtasks</i>",
    'create_type_habit': "✅ Habit-Goal\n<i>Linked to habit tracking</i>",
    'create_type_target': "🎯 Target\n<i>Reach a specific number</i>",
    'create_type_metric': "📊 Metric\n<i>Keep value in range</i>",
    'create_description': "📝 Add description (optional):\n\n<i>Send '-' to skip</i>",
    'create_parent': "🔗 Link to project?",
    'create_deadline': "📅 When is the deadline?",
    'create_tags': "🏷 Select tags (optional):",
    
    # For Target
    'create_target_value': "🎯 What's the target value?\n\nExample: 24 (books), 100 (km), 10000 (€)",
    'create_unit': "📏 Unit of measurement?\n\nExample: books, km, €, hours",
    
    # For Metric
    'create_target_range': "📊 What's the target range?\n\nEnter as MIN-MAX (e.g.: 73-77)",
    
    'create_confirm': """
✅ <b>Goal created!</b>

{type_emoji} {title}
📊 Type: {goal_type}
📁 Parent: {parent}
📅 Deadline: {deadline}
🏷 Tags: {tags}
""",
    
    # Edit
    'edit_title': "✏️ <b>Edit Goal</b>\n\n{emoji} {title}",
    'edit_select_field': "\nSelect field to edit:",
    'edit_field_title': "📝 Title",
    'edit_field_description': "📄 Description",
    'edit_field_deadline': "📅 Deadline",
    'edit_field_target': "🎯 Target value",
    'edit_field_range': "📊 Range",
    'edit_field_unit': "📏 Unit",
    'edit_field_tags': "🏷 Tags",
    'edit_new_title': "📝 Enter new title:",
    'edit_new_description': "📄 Enter new description:\n\n<i>Send '-' to clear</i>",
    'edit_new_deadline': "📅 Enter new date (DD.MM or DD.MM.YYYY):",
    'edit_new_target': "🎯 Enter new target value:",
    'edit_new_range': "📊 Enter new range (MIN-MAX):",
    'edit_new_unit': "📏 Enter new unit:",
    'edit_saved': "✅ Changes saved!",
    
    # Filters
    'filter_active': "📋 Active",
    'filter_completed': "✅ Completed",
    'filter_all': "📊 All",
    
    # Entries for Target/Metric
    'entry_prompt': "📊 Enter value:",
    'entry_added': "✅ Entry added!\n\nProgress: {current}/{target} ({progress}%)",
    'entry_metric_added': "✅ Entry added!\n\nCurrent: {value} {unit}\nTarget range: {min}-{max}",
    
    # Pace
    'pace_on_track': "📈 On track! Keep it up!",
    'pace_behind': "⚠️ Slightly behind schedule",
    'pace_ahead': "🚀 Ahead of schedule!",
    
    # Actions
    'marked_complete': "✅ Goal completed!",
    'marked_active': "📋 Goal reactivated!",
    'deleted': "🗑 Goal deleted.",
    'not_found': "❌ Goal not found.",
}

# ═══════════════════════════════════════════════════════════════════════════════
#                                HABITS
# ═══════════════════════════════════════════════════════════════════════════════

HABITS = {
    'title_today': "✅ <b>Today's Habits</b>",
    'title_all': "✅ <b>All Habits</b>",
    'empty': "📭 No habits. Add your first one!",
    'empty_today': "📭 No habits scheduled for today.",
    
    # View
    'view_title': "✅ <b>{title}</b>",
    'view_frequency': "📅 Frequency: {frequency}",
    'view_time': "⏰ Time: {time}",
    'view_duration': "⏱ Duration: {duration} min",
    'view_streak': "🔥 Current streak: {streak} days",
    'view_longest': "🏆 Longest streak: {longest} days",
    'view_parent': "📁 Project: {parent}",
    'view_total': "📈 Total completions: {total}",
    
    # Frequency display
    'freq_daily': "Daily",
    'freq_weekdays': "Weekdays (Mon-Fri)",
    'freq_weekends': "Weekends (Sat-Sun)",
    'freq_custom': "{days}",
    
    # Creation
    'create_title': "✅ <b>New Habit</b>\n\nWhat habit do you want to build?",
    'create_frequency': "📅 How often?",
    'create_days': "📅 Which days?\n\n<i>Select and press Done</i>",
    'create_time': "⏰ Reminder time?",
    'create_time_custom': "⏰ Enter time (HH:MM):",
    'create_duration': "⏱ Duration in minutes?\n\n<i>Send '-' to skip</i>",
    'create_parent': "🔗 Link to project?",
    
    'create_confirm': """
✅ <b>Habit created!</b>

✅ {title}
📅 Frequency: {frequency}
⏰ Time: {time}
⏱ Duration: {duration}
📁 Project: {parent}
""",
    
    # Edit
    'edit_title': "✏️ <b>Edit Habit</b>\n\n✅ {title}",
    'edit_select_field': "\nSelect field to edit:",
    'edit_field_title': "📝 Title",
    'edit_field_frequency': "📅 Frequency",
    'edit_field_time': "⏰ Time",
    'edit_field_duration': "⏱ Duration",
    'edit_field_parent': "📁 Project",
    'edit_new_title': "📝 Enter new title:",
    'edit_new_time': "⏰ Enter new time (HH:MM):",
    'edit_new_duration': "⏱ Enter new duration (minutes):",
    'edit_saved': "✅ Changes saved!",
    'edit_select_frequency': "📅 Select new frequency:",
    'edit_select_days': "📅 Select days:",
    
    # Actions
    'marked_done': "✅ «{title}» completed!\n\n🔥 Streak: {streak} days",
    'marked_skip': "⏭ «{title}» skipped\n\n<i>Streak preserved</i>",
    'deleted': "🗑 Habit deleted.",
    'not_found': "❌ Habit not found.",
    
    # Statistics
    'stats_title': "📊 <b>Statistics: {title}</b>",
    'stats_current_streak': "🔥 Current streak: <b>{streak}</b> days",
    'stats_longest_streak': "🏆 Longest streak: <b>{longest}</b> days",
    'stats_month': "📅 This month: {done}/{total} ({rate}%)",
    'stats_total': "📈 Total completions: {total}",
    'stats_template': """
📊 <b>Statistics: {title}</b>

🔥 Current streak: <b>{current_streak}</b> days
🏆 Longest streak: <b>{longest_streak}</b> days

📅 This month: {month_done}/{month_total} ({month_rate}%)
📈 Total completions: {total_done}
""",
}

# ═══════════════════════════════════════════════════════════════════════════════
#                           RECURRING TASKS
# ═══════════════════════════════════════════════════════════════════════════════

RECURRING = {
    'title': "🔄 <b>Recurring Tasks</b>",
    'empty': "📭 No recurring tasks.",
    
    # View
    'view_recurrence': "📅 Repeats: {recurrence}",
    'view_time': "⏰ Time: {start} - {end}",
    'view_fixed': "📌 Fixed time: {is_fixed}",
    
    # Creation
    'create_title': "🔄 <b>New Recurring Task</b>\n\nWhat event is this?",
    'create_recurrence': "📅 How often does it repeat?",
    'create_days': "📅 Which days?",
    'create_time_start': "⏰ Start time (HH:MM):",
    'create_time_end': "⏰ End time (HH:MM or skip):",
    'create_is_fixed': "📌 Fixed time?\n\n<i>Fixed = doesn't auto-shift (school, work)</i>",
    
    'create_confirm': """
✅ <b>Recurring task created!</b>

🔄 {title}
📅 Repeats: {recurrence}
⏰ Time: {time_start} - {time_end}
📌 Fixed: {is_fixed}
""",
    
    # Actions
    'marked_done': "✅ «{title}» completed! [#{occurrence_number}]",
    'marked_skip': "⏭ «{title}» skipped",
}

# ═══════════════════════════════════════════════════════════════════════════════
#                              BUTTONS
# ═══════════════════════════════════════════════════════════════════════════════

BUTTONS = {
    'cancel': "❌ Cancel",
    'skip': "⏭ Skip",
    'back': "◀️ Back",
    'done': "✅ Done",
    'add': "➕ Add",
    'edit': "✏️ Edit",
    'delete': "🗑 Delete",
    'refresh': "🔄 Refresh",
    'confirm': "✅ Confirm",
    'yes': "✅ Yes",
    'no': "❌ No",
    'clear': "🧹 Clear",
    'none': "⏭ None",
    'reply_yes': "Yes",
    'reply_no': "No",
    'input_placeholder': "Choose action...",
    
    # Navigation
    'nav_today': "📅 Today",
    'nav_tasks': "📋 Tasks",
    'nav_goals': "🎯 Goals",
    'nav_habits': "✅ Habits",
    'nav_books': "📚 Books",
    'nav_settings': "⚙️ Settings",
    
    # Priorities
    'priority_urgent': "🔴 Urgent",
    'priority_high': "🟠 High",
    'priority_medium': "🟡 Medium",
    'priority_low': "🟢 Low",
    
    # Deadlines
    'deadline_today': "📅 Today",
    'deadline_tomorrow': "📅 Tomorrow",
    'deadline_week': "📅 This week",
    'deadline_month': "📅 This month",
    'deadline_quarter': "📅 Quarter",
    'deadline_year': "📅 Year",
    'deadline_custom': "📅 Enter date",
    'deadline_none': "⏭ No deadline",
    
    # Time
    'time_morning': "🌅 08:00",
    'time_noon': "☀️ 12:00",
    'time_evening': "🌆 18:00",
    'time_night': "🌙 21:00",
    'time_custom': "⏰ Enter time",
    'time_none': "⏭ No time",
    
    # Frequency
    'freq_daily': "📅 Daily",
    'freq_weekdays': "📅 Weekdays",
    'freq_weekends': "📅 Weekends",
    'freq_custom': "📅 Select days",
    
    # Recurring
    'recurring_daily': "📅 Daily",
    'recurring_weekdays': "📅 Weekdays",
    'recurring_custom': "📅 Select days",
    'recurring_none': "⏭ Not recurring",
    
    # Days
    'day_mon': "Mon",
    'day_tue': "Tue",
    'day_wed': "Wed",
    'day_thu': "Thu",
    'day_fri': "Fri",
    'day_sat': "Sat",
    'day_sun': "Sun",
}

# ═══════════════════════════════════════════════════════════════════════════════
#                              DOMAINS
# ═══════════════════════════════════════════════════════════════════════════════

DOMAINS = {
    'health': "🏃 Health",
    'learning': "📚 Learning",
    'career': "💼 Career",
    'finance': "💰 Finance",
    'relationships': "👥 Relationships",
    'growth': "🌱 Growth",
    'home': "🏠 Home",
    'custom': "➕ Other",
}

# ═══════════════════════════════════════════════════════════════════════════════
#                              ERRORS
# ═══════════════════════════════════════════════════════════════════════════════

ERRORS = {
    'general': "❌ An error occurred. Please try again.",
    'not_found': "❌ Not found.",
    'invalid_input': "❌ Invalid input. Please try again.",
    'invalid_date': "❌ Invalid date format. Use DD.MM or DD.MM.YYYY",
    'invalid_time': "❌ Invalid time format. Use HH:MM",
    'invalid_number': "❌ Please enter a number.",
    'invalid_range': "❌ Invalid range format. Use MIN-MAX (e.g.: 70-80)",
    'past_date': "❌ Date cannot be in the past.",
    'empty_title': "❌ Title cannot be empty.",
}

# ═══════════════════════════════════════════════════════════════════════════════
#                              SETTINGS
# ═══════════════════════════════════════════════════════════════════════════════

SETTINGS = {
    'title': "⚙️ <b>Settings</b>",
    'language': "🌐 Language",
    'language_current': "Current: {lang}",
    'timezone': "🕐 Timezone",
    'timezone_current': "Current: {tz}",
    'morning_time': "🌅 Morning review",
    'morning_time_current': "Current: {time}",
    'evening_time': "🌙 Evening summary",
    'evening_time_current': "Current: {time}",
    'notifications': "🔔 Notifications",
    'notifications_on': "Enabled",
    'notifications_off': "Disabled",
    'saved': "✅ Settings saved!",

    # Keyboard labels
    'btn_language': "🌐 Language: {label}",
    'btn_morning': "🌅 Morning review: {time}",
    'btn_evening': "🌙 Evening summary: {time}",
    'btn_timezone': "🕐 Timezone: {tz}",
    'btn_test': "🔔 Test notifications",
    'disabled': "🔕 disabled",

    # Language selection
    'choose_language': "🌐 <b>Choose language / Оберіть мову:</b>",
    'language_changed': "✅ Language changed: {lang}",

    # Morning
    'morning_prompt': "🌅 <b>Morning review time:</b>\n\n<i>Bot will send a summary of tasks and habits for the day.</i>",
    'morning_custom_prompt': "🌅 Enter morning review time (HH:MM):",
    'morning_other': "✏️ Other time",
    'morning_off': "🔕 Disable",
    'morning_set': "✅ Morning review: {time}",

    # Evening
    'evening_prompt': "🌙 <b>Evening summary time:</b>\n\n<i>Bot will send a summary of completed tasks and habits.</i>",
    'evening_custom_prompt': "🌙 Enter evening summary time (HH:MM):",
    'evening_other': "✏️ Other time",
    'evening_off': "🔕 Disable",
    'evening_set': "✅ Evening summary: {time}",

    # Timezone
    'timezone_prompt': "🕐 <b>Timezone:</b>\n\n<i>Affects notification times.</i>",
    'timezone_set': "✅ Timezone: {tz}",

    # Test
    'test_sent': "✅ Test notification sent!",
    'test_error': "❌ Error: {error}",

    # Errors
    'invalid_time': "❌ Invalid format. Enter time as HH:MM (e.g., {example}):",
    'invalid_time_value': "❌ Invalid time. Try again:",
}

# ═══════════════════════════════════════════════════════════════════════════════
#                              COMMON
# ═══════════════════════════════════════════════════════════════════════════════

COMMON = {
    'main_menu': "🏠 <b>Main menu</b>",
    'books_stub': "📚 <b>Books</b>\n\n<i>Coming soon...</i>",
    'no_active_action': "No active action to cancel.",
    'language_changed': "✅ Language changed to: {lang}",
}

# ═══════════════════════════════════════════════════════════════════════════════
#                              MOTIVATION
# ═══════════════════════════════════════════════════════════════════════════════

MOTIVATION = {
    'streak_lost': "😢 Streak lost. But every master was once a beginner. Start again!",
    'streak_milestone_7': "🎉 7 days! One week down!",
    'streak_milestone_14': "💪 14 days! Two weeks of consistency!",
    'streak_milestone_30': "🏆 30 days! One month of dedication!",
    'streak_milestone_60': "⭐ 60 days! Two months strong!",
    'streak_milestone_90': "🌟 90 days! Three months! You're unstoppable!",
    'streak_milestone_100': "💎 100 days! Century club member!",
    'streak_milestone_365': "👑 365 days! One year! You're a legend!",
    'all_done_today': "🌟 Everything done for today! You're amazing!",
    'good_progress': "💪 Great progress! Keep it up!",
    'almost_there': "🔥 Almost there! Just a bit more!",
}

# ═══════════════════════════════════════════════════════════════════════════════
#                              MENU
# ═══════════════════════════════════════════════════════════════════════════════

MENU = {
    'main': "🏠 Main menu",
    'tasks': "📋 Tasks",
    'goals': "🎯 Goals",
    'habits': "✅ Habits",
    'books': "📚 Books",
    'words': "🇩🇪 Dictionary",
    'stats': "📊 Statistics",
    'today': "📅 Today",
    'settings': "⚙️ Settings",
    'back': "◀️ Back",
    'back_menu': "◀️ To menu",
    'yes': "✅ Yes",
    'no': "❌ No",
}
