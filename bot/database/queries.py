"""
SQL запити для роботи з даними.
LifeHub Bot v4.0

ЄДИНИЙ ФАЙЛ для всіх запитів.
Всі функції використовують async with get_connection() as db.
"""

import json
from datetime import datetime, date, timedelta
from typing import Optional, List, Dict, Any
from bot.database.models import get_connection


# ╔════════════════════════════════════════════════════════════════════════════╗
# ║                           USER SETTINGS                                      ║
# ╚════════════════════════════════════════════════════════════════════════════╝

async def get_user_settings(user_id: int) -> Optional[Dict[str, Any]]:
    """Отримати налаштування користувача."""
    async with get_connection() as db:
        cursor = await db.execute(
            "SELECT * FROM user_settings WHERE user_id = ?",
            (user_id,)
        )
        row = await cursor.fetchone()
        return dict(row) if row else None


async def get_user_language(user_id: int) -> str:
    """Отримати мову користувача."""
    settings = await get_user_settings(user_id)
    return settings['language'] if settings else 'uk'


async def upsert_user_settings(user_id: int, **kwargs) -> None:
    """Створити або оновити налаштування."""
    async with get_connection() as db:
        cursor = await db.execute(
            "SELECT 1 FROM user_settings WHERE user_id = ?",
            (user_id,)
        )
        exists = await cursor.fetchone()

        if exists:
            if kwargs:
                fields = ", ".join(f"{k} = ?" for k in kwargs.keys())
                values = list(kwargs.values()) + [user_id]
                await db.execute(
                    f"UPDATE user_settings SET {fields} WHERE user_id = ?",
                    values
                )
        else:
            kwargs['user_id'] = user_id
            columns = ", ".join(kwargs.keys())
            placeholders = ", ".join("?" * len(kwargs))
            await db.execute(
                f"INSERT INTO user_settings ({columns}) VALUES ({placeholders})",
                list(kwargs.values())
            )

        await db.commit()


# ╔════════════════════════════════════════════════════════════════════════════╗
# ║                              TASKS                                           ║
# ╚════════════════════════════════════════════════════════════════════════════╝

async def create_task(
    user_id: int,
    title: str,
    description: Optional[str] = None,
    priority: int = 2,
    deadline: Optional[str] = None,
    scheduled_time: Optional[str] = None,
    scheduled_end: Optional[str] = None,
    estimated_minutes: Optional[int] = None,
    is_recurring: bool = False,
    recurrence_rule: Optional[str] = None,
    recurrence_days: Optional[str] = None,
    is_fixed: bool = False,
    goal_id: Optional[int] = None,
) -> int:
    """Створити задачу. Повертає ID."""
    async with get_connection() as db:
        cursor = await db.execute(
            """
            INSERT INTO tasks (
                user_id, title, description, priority, deadline,
                scheduled_time, scheduled_end, estimated_minutes,
                is_recurring, recurrence_rule, recurrence_days,
                is_fixed, goal_id
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (user_id, title, description, priority, deadline,
             scheduled_time, scheduled_end, estimated_minutes,
             int(is_recurring), recurrence_rule, recurrence_days,
             int(is_fixed), goal_id)
        )
        await db.commit()
        return cursor.lastrowid


async def get_task_by_id(task_id: int, user_id: int = None) -> Optional[Dict[str, Any]]:
    """Отримати задачу за ID з назвою проєкту."""
    async with get_connection() as db:
        cursor = await db.execute(
            """
            SELECT
                t.id, t.title, t.priority, t.deadline,
                t.scheduled_time, t.goal_id, t.is_completed,
                t.is_recurring, t.recurrence_rule, t.recurrence_days,
                t.is_fixed, t.scheduled_end, t.created_at,
                g.title as goal_title
            FROM tasks t
            LEFT JOIN goals g ON t.goal_id = g.id
            WHERE t.id = ?
            """,
            (task_id,)
        )
        row = await cursor.fetchone()
        return dict(row) if row else None


async def get_tasks_today(user_id: int) -> List[Dict[str, Any]]:
    """Задачі на сьогодні: one-time з deadline <= today."""
    today = date.today().isoformat()
    async with get_connection() as db:
        cursor = await db.execute(
            """
            SELECT t.*, g.title as goal_title
            FROM tasks t
            LEFT JOIN goals g ON t.goal_id = g.id
            WHERE t.user_id = ?
              AND t.is_completed = 0
              AND t.is_recurring = 0
              AND t.deadline IS NOT NULL
              AND DATE(t.deadline) <= ?
            ORDER BY t.priority ASC, t.scheduled_time ASC, t.deadline ASC
            """,
            (user_id, today)
        )
        rows = await cursor.fetchall()
        return [dict(row) for row in rows]


async def get_tasks_inbox(user_id: int) -> List[Dict[str, Any]]:
    """GTD Inbox: задачі без дедлайну і без проєкту."""
    async with get_connection() as db:
        cursor = await db.execute(
            """
            SELECT * FROM tasks
            WHERE user_id = ?
              AND is_completed = 0
              AND is_recurring = 0
              AND deadline IS NULL
              AND goal_id IS NULL
            ORDER BY created_at DESC
            """,
            (user_id,)
        )
        rows = await cursor.fetchall()
        return [dict(row) for row in rows]


async def get_tasks_all(user_id: int, include_completed: bool = False) -> List[Dict[str, Any]]:
    """Отримати всі задачі (one-time + recurring)."""
    async with get_connection() as db:
        query = """
            SELECT t.*, g.title as goal_title
            FROM tasks t
            LEFT JOIN goals g ON t.goal_id = g.id
            WHERE t.user_id = ?
        """
        if not include_completed:
            query += " AND (t.is_recurring = 1 OR t.is_completed = 0)"
        query += " ORDER BY t.is_recurring ASC, t.priority ASC, t.deadline ASC"

        cursor = await db.execute(query, (user_id,))
        rows = await cursor.fetchall()
        return [dict(row) for row in rows]


async def get_tasks_by_goal(goal_id: int, user_id: int) -> List[Dict[str, Any]]:
    """Отримати задачі прив'язані до цілі."""
    async with get_connection() as db:
        cursor = await db.execute(
            """
            SELECT * FROM tasks
            WHERE user_id = ? AND goal_id = ?
            ORDER BY is_completed ASC, priority ASC, deadline ASC
            """,
            (user_id, goal_id)
        )
        rows = await cursor.fetchall()
        return [dict(row) for row in rows]


async def complete_task(task_id: int, user_id: int) -> bool:
    """Позначити one-time задачу виконаною."""
    async with get_connection() as db:
        cursor = await db.execute(
            "SELECT goal_id FROM tasks WHERE id = ? AND user_id = ?",
            (task_id, user_id)
        )
        task_row = await cursor.fetchone()
        goal_id = task_row['goal_id'] if task_row else None

        cursor = await db.execute(
            """
            UPDATE tasks
            SET is_completed = 1, completed_at = ?
            WHERE id = ? AND user_id = ? AND is_recurring = 0
            """,
            (datetime.now().isoformat(), task_id, user_id)
        )
        await db.commit()
        success = cursor.rowcount > 0

    if success and goal_id:
        await recalculate_project_progress(goal_id, user_id)

    return success


async def uncomplete_task(task_id: int, user_id: int) -> bool:
    """Скасувати виконання задачі."""
    async with get_connection() as db:
        cursor = await db.execute(
            """
            UPDATE tasks
            SET is_completed = 0, completed_at = NULL
            WHERE id = ? AND user_id = ?
            """,
            (task_id, user_id)
        )
        await db.commit()
        return cursor.rowcount > 0


async def update_task(task_id: int, **kwargs) -> bool:
    """Оновити поля задачі."""
    if not kwargs:
        return False

    # Спеціальна обробка goal_id: -1 означає видалення зв'язку
    if 'goal_id' in kwargs:
        val = kwargs['goal_id']
        kwargs['goal_id'] = val if val and val != -1 else None

    # Спеціальна обробка is_completed
    if 'is_completed' in kwargs:
        kwargs['is_completed'] = 1 if kwargs['is_completed'] else 0
        if kwargs['is_completed']:
            kwargs['completed_at'] = datetime.now().isoformat()

    fields = ", ".join(f"{key} = ?" for key in kwargs.keys())
    values = list(kwargs.values()) + [task_id]

    async with get_connection() as db:
        cursor = await db.execute(
            f"UPDATE tasks SET {fields} WHERE id = ?",
            values
        )
        await db.commit()
        return cursor.rowcount > 0


async def delete_task(task_id: int, user_id: int) -> bool:
    """Видалити задачу."""
    async with get_connection() as db:
        cursor = await db.execute(
            "DELETE FROM tasks WHERE id = ? AND user_id = ?",
            (task_id, user_id)
        )
        await db.commit()
        return cursor.rowcount > 0


# ╔════════════════════════════════════════════════════════════════════════════╗
# ║                         RECURRING TASKS                                      ║
# ╚════════════════════════════════════════════════════════════════════════════╝

async def get_recurring_tasks(user_id: int) -> List[Dict[str, Any]]:
    """Отримати всі recurring задачі."""
    async with get_connection() as db:
        cursor = await db.execute(
            """
            SELECT t.*, g.title as goal_title
            FROM tasks t
            LEFT JOIN goals g ON t.goal_id = g.id
            WHERE t.user_id = ? AND t.is_recurring = 1
            ORDER BY t.scheduled_time ASC
            """,
            (user_id,)
        )
        rows = await cursor.fetchall()
        return [dict(row) for row in rows]


async def get_recurring_tasks_for_weekday(user_id: int, weekday: int) -> List[Dict[str, Any]]:
    """Recurring задачі для дня тижня. weekday: 1=Пн, 7=Нд (ISO)."""
    async with get_connection() as db:
        cursor = await db.execute(
            """
            SELECT t.*, g.title as goal_title
            FROM tasks t
            LEFT JOIN goals g ON t.goal_id = g.id
            WHERE t.user_id = ?
              AND t.is_recurring = 1
              AND (
                  t.recurrence_rule = 'daily'
                  OR (t.recurrence_rule = 'weekdays' AND ? BETWEEN 1 AND 5)
                  OR (t.recurrence_rule = 'custom' AND t.recurrence_days LIKE '%' || ? || '%')
              )
            ORDER BY t.is_fixed DESC, t.scheduled_time ASC
            """,
            (user_id, weekday, str(weekday))
        )
        rows = await cursor.fetchall()
        return [dict(row) for row in rows]


# ╔════════════════════════════════════════════════════════════════════════════╗
# ║                         TASK OCCURRENCES                                     ║
# ╚════════════════════════════════════════════════════════════════════════════╝

async def get_or_create_occurrence(task_id: int, user_id: int, for_date: date = None) -> Dict[str, Any]:
    """Отримати або створити occurrence для recurring task на дату."""
    for_date = for_date or date.today()
    date_str = for_date.isoformat()

    async with get_connection() as db:
        cursor = await db.execute(
            "SELECT * FROM task_occurrences WHERE task_id = ? AND date = ?",
            (task_id, date_str)
        )
        row = await cursor.fetchone()

        if row:
            return dict(row)

        cursor = await db.execute(
            "SELECT COUNT(*) FROM task_occurrences WHERE task_id = ?",
            (task_id,)
        )
        count = (await cursor.fetchone())[0]
        occurrence_number = count + 1

        cursor = await db.execute(
            """
            INSERT INTO task_occurrences (task_id, user_id, date, occurrence_number, status)
            VALUES (?, ?, ?, ?, 'pending')
            """,
            (task_id, user_id, date_str, occurrence_number)
        )
        await db.commit()

        return {
            'id': cursor.lastrowid,
            'task_id': task_id,
            'user_id': user_id,
            'date': date_str,
            'occurrence_number': occurrence_number,
            'status': 'pending',
            'notes': None,
            'completed_at': None
        }


async def complete_occurrence(task_id: int, user_id: int, for_date: date = None) -> bool:
    """Позначити occurrence як виконане."""
    for_date = for_date or date.today()
    date_str = for_date.isoformat()

    async with get_connection() as db:
        cursor = await db.execute(
            """
            UPDATE task_occurrences
            SET status = 'done', completed_at = ?
            WHERE task_id = ? AND user_id = ? AND date = ?
            """,
            (datetime.now().isoformat(), task_id, user_id, date_str)
        )
        await db.commit()
        return cursor.rowcount > 0


async def uncomplete_occurrence(task_id: int, user_id: int, for_date: date = None) -> bool:
    """Скасувати виконання occurrence."""
    for_date = for_date or date.today()
    date_str = for_date.isoformat()

    async with get_connection() as db:
        cursor = await db.execute(
            """
            UPDATE task_occurrences
            SET status = 'pending', completed_at = NULL
            WHERE task_id = ? AND user_id = ? AND date = ?
            """,
            (task_id, user_id, date_str)
        )
        await db.commit()
        return cursor.rowcount > 0


async def skip_occurrence(task_id: int, user_id: int, for_date: date = None, notes: str = None) -> bool:
    """Пропустити occurrence."""
    for_date = for_date or date.today()
    date_str = for_date.isoformat()

    async with get_connection() as db:
        cursor = await db.execute(
            """
            UPDATE task_occurrences
            SET status = 'skipped', notes = ?
            WHERE task_id = ? AND user_id = ? AND date = ?
            """,
            (notes, task_id, user_id, date_str)
        )
        await db.commit()
        return cursor.rowcount > 0


async def unskip_occurrence(task_id: int, user_id: int, for_date: date = None) -> bool:
    """Скасувати пропуск occurrence."""
    for_date = for_date or date.today()
    date_str = for_date.isoformat()

    async with get_connection() as db:
        cursor = await db.execute(
            """
            UPDATE task_occurrences
            SET status = 'pending', notes = NULL
            WHERE task_id = ? AND user_id = ? AND date = ?
            """,
            (task_id, user_id, date_str)
        )
        await db.commit()
        return cursor.rowcount > 0


async def get_task_occurrence_stats(task_id: int) -> Dict[str, Any]:
    """Статистика по recurring task."""
    async with get_connection() as db:
        cursor = await db.execute(
            """
            SELECT
                COUNT(*) as total,
                SUM(CASE WHEN status = 'done' THEN 1 ELSE 0 END) as done,
                SUM(CASE WHEN status = 'skipped' THEN 1 ELSE 0 END) as skipped
            FROM task_occurrences WHERE task_id = ?
            """,
            (task_id,)
        )
        row = await cursor.fetchone()
        total = row['total'] or 0
        done = row['done'] or 0

        return {
            'total': total,
            'done': done,
            'skipped': row['skipped'] or 0,
            'success_rate': int(done / total * 100) if total > 0 else 0
        }


# ╔════════════════════════════════════════════════════════════════════════════╗
# ║                               GOALS                                          ║
# ╚════════════════════════════════════════════════════════════════════════════╝

def _parse_goal(row) -> Dict[str, Any]:
    """Парсинг рядка цілі з JSON полями."""
    goal = dict(row)
    try:
        goal['domain_tags'] = json.loads(goal.get('domain_tags') or '[]')
    except (json.JSONDecodeError, TypeError):
        goal['domain_tags'] = []
    return goal


async def create_goal(
    user_id: int,
    title: str,
    goal_type: str,
    description: str = None,
    parent_id: int = None,
    deadline: str = None,
    domain_tags: List[str] = None,
    frequency: str = None,
    schedule_days: str = None,
    reminder_time: str = None,
    duration_minutes: int = None,
    target_value: float = None,
    unit: str = None,
    target_min: float = None,
    target_max: float = None,
) -> int:
    """Створити ціль."""
    async with get_connection() as db:
        tags_json = json.dumps(domain_tags or [])
        cursor = await db.execute(
            """
            INSERT INTO goals (
                user_id, title, description, goal_type, parent_id, deadline,
                domain_tags, frequency, schedule_days, reminder_time, duration_minutes,
                target_value, unit, target_min, target_max
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (user_id, title, description, goal_type, parent_id, deadline,
             tags_json, frequency, schedule_days, reminder_time, duration_minutes,
             target_value, unit, target_min, target_max)
        )
        await db.commit()
        return cursor.lastrowid


async def get_goal_by_id(goal_id: int, user_id: int = None) -> Optional[Dict[str, Any]]:
    """Отримати ціль за ID."""
    async with get_connection() as db:
        if user_id:
            cursor = await db.execute(
                "SELECT * FROM goals WHERE id = ? AND user_id = ?",
                (goal_id, user_id)
            )
        else:
            cursor = await db.execute(
                "SELECT * FROM goals WHERE id = ?",
                (goal_id,)
            )
        row = await cursor.fetchone()
        return _parse_goal(row) if row else None


async def get_goals_by_type(user_id: int, goal_type: str, status: str = 'active') -> List[Dict[str, Any]]:
    """Отримати цілі за типом."""
    async with get_connection() as db:
        cursor = await db.execute(
            """
            SELECT * FROM goals
            WHERE user_id = ? AND goal_type = ? AND status = ?
            ORDER BY created_at DESC
            """,
            (user_id, goal_type, status)
        )
        rows = await cursor.fetchall()
        return [_parse_goal(row) for row in rows]


async def get_all_goals(user_id: int, status: str = None) -> List[Dict[str, Any]]:
    """Отримати всі цілі."""
    async with get_connection() as db:
        if status:
            cursor = await db.execute(
                """
                SELECT * FROM goals
                WHERE user_id = ? AND status = ?
                ORDER BY goal_type, created_at DESC
                """,
                (user_id, status)
            )
        else:
            cursor = await db.execute(
                """
                SELECT * FROM goals
                WHERE user_id = ?
                ORDER BY status, goal_type, created_at DESC
                """,
                (user_id,)
            )
        rows = await cursor.fetchall()
        return [_parse_goal(row) for row in rows]


async def get_projects(user_id: int, status: str = 'active') -> List[Dict[str, Any]]:
    """Отримати проєкти для вибору батьківської цілі."""
    return await get_goals_by_type(user_id, 'project', status)


async def get_child_goals(parent_id: int, user_id: int) -> List[Dict[str, Any]]:
    """Отримати дочірні цілі проєкту."""
    async with get_connection() as db:
        cursor = await db.execute(
            """
            SELECT * FROM goals
            WHERE user_id = ? AND parent_id = ?
            ORDER BY goal_type, created_at DESC
            """,
            (user_id, parent_id)
        )
        rows = await cursor.fetchall()
        return [_parse_goal(row) for row in rows]


async def update_goal(goal_id: int, user_id: int = None, **kwargs) -> bool:
    """Оновити поля цілі."""
    if not kwargs:
        return False

    if 'domain_tags' in kwargs and isinstance(kwargs['domain_tags'], list):
        kwargs['domain_tags'] = json.dumps(kwargs['domain_tags'])

    fields = ", ".join(f"{key} = ?" for key in kwargs.keys())
    values = list(kwargs.values())

    if user_id:
        values += [goal_id, user_id]
        where = "WHERE id = ? AND user_id = ?"
    else:
        values += [goal_id]
        where = "WHERE id = ?"

    async with get_connection() as db:
        cursor = await db.execute(
            f"UPDATE goals SET {fields} {where}",
            values
        )
        await db.commit()
        return cursor.rowcount > 0


async def complete_goal(goal_id: int, user_id: int) -> bool:
    """Завершити ціль."""
    async with get_connection() as db:
        cursor = await db.execute(
            "SELECT parent_id FROM goals WHERE id = ? AND user_id = ?",
            (goal_id, user_id)
        )
        row = await cursor.fetchone()
        parent_id = row['parent_id'] if row else None

        cursor = await db.execute(
            """
            UPDATE goals
            SET status = 'completed', progress = 100, completed_at = ?
            WHERE id = ? AND user_id = ?
            """,
            (datetime.now().isoformat(), goal_id, user_id)
        )
        await db.commit()
        success = cursor.rowcount > 0

    if success and parent_id:
        await recalculate_project_progress(parent_id, user_id)

    return success


async def restore_goal(goal_id: int, user_id: int) -> bool:
    """Повернути ціль в активні."""
    async with get_connection() as db:
        cursor = await db.execute(
            """
            UPDATE goals
            SET status = 'active', completed_at = NULL
            WHERE id = ? AND user_id = ?
            """,
            (goal_id, user_id)
        )
        await db.commit()
        return cursor.rowcount > 0


async def delete_goal(goal_id: int, user_id: int) -> bool:
    """Видалити ціль."""
    async with get_connection() as db:
        cursor = await db.execute(
            "DELETE FROM goals WHERE id = ? AND user_id = ?",
            (goal_id, user_id)
        )
        await db.commit()
        return cursor.rowcount > 0


# ╔════════════════════════════════════════════════════════════════════════════╗
# ║                            PROJECT PROGRESS                                  ║
# ╚════════════════════════════════════════════════════════════════════════════╝

async def recalculate_project_progress(project_id: int, user_id: int) -> int:
    """Перераховує прогрес Project на основі дочірніх цілей і задач."""
    async with get_connection() as db:
        cursor = await db.execute(
            "SELECT progress, status FROM goals WHERE parent_id = ? AND user_id = ?",
            (project_id, user_id)
        )
        children = await cursor.fetchall()

        cursor = await db.execute(
            "SELECT is_completed FROM tasks WHERE goal_id = ? AND user_id = ? AND is_recurring = 0",
            (project_id, user_id)
        )
        tasks = await cursor.fetchall()

        total_items = len(children) + len(tasks)
        if total_items == 0:
            return 0

        total_progress = 0
        for child in children:
            if child['status'] == 'completed':
                total_progress += 100
            else:
                total_progress += (child['progress'] or 0)

        for task in tasks:
            if task['is_completed']:
                total_progress += 100

        avg_progress = int(total_progress / total_items)

        await db.execute(
            "UPDATE goals SET progress = ? WHERE id = ?",
            (avg_progress, project_id)
        )
        await db.commit()

        # Якщо цей проєкт сам є дочірнім — оновити батька
        cursor = await db.execute(
            "SELECT parent_id FROM goals WHERE id = ?",
            (project_id,)
        )
        row = await cursor.fetchone()

    if row and row['parent_id']:
        await recalculate_project_progress(row['parent_id'], user_id)

    return avg_progress


# ╔════════════════════════════════════════════════════════════════════════════╗
# ║                              HABITS                                          ║
# ╚════════════════════════════════════════════════════════════════════════════╝

async def get_habits_today(user_id: int) -> List[Dict[str, Any]]:
    """Отримати звички на сьогодні з їх статусом."""
    today = date.today()
    weekday = today.isoweekday()
    today_iso = today.isoformat()

    async with get_connection() as db:
        cursor = await db.execute(
            """
            SELECT g.*, hl.status as today_status
            FROM goals g
            LEFT JOIN habit_logs hl ON g.id = hl.goal_id AND hl.date = ?
            WHERE g.user_id = ?
              AND g.goal_type = 'habit'
              AND g.status = 'active'
              AND (
                  g.frequency = 'daily'
                  OR (g.frequency = 'weekdays' AND ? BETWEEN 1 AND 5)
                  OR (g.frequency = 'custom' AND g.schedule_days LIKE '%' || ? || '%')
              )
            ORDER BY g.reminder_time, g.title
            """,
            (today_iso, user_id, weekday, str(weekday))
        )
        rows = await cursor.fetchall()
        return [_parse_goal(row) for row in rows]


async def get_habits_for_reminder(user_id: int, time_str: str) -> List[Dict[str, Any]]:
    """Звички для нагадування: reminder_time збігається, ще не виконана."""
    today = date.today()
    weekday = today.isoweekday()
    today_iso = today.isoformat()

    async with get_connection() as db:
        cursor = await db.execute(
            """
            SELECT g.*, hl.status as today_status
            FROM goals g
            LEFT JOIN habit_logs hl ON g.id = hl.goal_id AND hl.date = ?
            WHERE g.user_id = ?
              AND g.goal_type = 'habit'
              AND g.status = 'active'
              AND g.reminder_time = ?
              AND hl.status IS NULL
              AND (
                  g.frequency = 'daily'
                  OR (g.frequency = 'weekdays' AND ? BETWEEN 1 AND 5)
                  OR (g.frequency = 'custom' AND g.schedule_days LIKE '%' || ? || '%')
              )
            """,
            (today_iso, user_id, time_str, weekday, str(weekday))
        )
        rows = await cursor.fetchall()
        return [_parse_goal(row) for row in rows]


async def get_tasks_for_reminder(user_id: int, time_str: str) -> List[Dict[str, Any]]:
    """Задачі з нагадуванням на конкретний час."""
    today = date.today()
    today_iso = today.isoformat()
    weekday = today.isoweekday()

    tasks = []
    async with get_connection() as db:
        # One-time tasks
        cursor = await db.execute(
            """
            SELECT * FROM tasks
            WHERE user_id = ?
              AND is_recurring = 0
              AND is_completed = 0
              AND scheduled_time = ?
              AND (deadline = ? OR deadline IS NULL)
            """,
            (user_id, time_str, today_iso)
        )
        rows = await cursor.fetchall()
        tasks.extend([dict(row) for row in rows])

        # Recurring tasks
        cursor = await db.execute(
            """
            SELECT t.* FROM tasks t
            LEFT JOIN task_occurrences o
                ON t.id = o.task_id AND o.date = ?
            WHERE t.user_id = ?
              AND t.is_recurring = 1
              AND t.scheduled_time = ?
              AND (o.status IS NULL OR o.status = 'pending')
              AND (
                  t.recurrence_rule = 'daily'
                  OR (t.recurrence_rule = 'weekdays' AND ? BETWEEN 1 AND 5)
                  OR (t.recurrence_rule = 'custom' AND t.recurrence_days LIKE '%' || ? || '%')
              )
            """,
            (today_iso, user_id, time_str, weekday, str(weekday))
        )
        rows = await cursor.fetchall()
        tasks.extend([dict(row) for row in rows])

    return tasks


async def log_habit(goal_id: int, user_id: int, status: str, notes: str = None) -> int:
    """Залогувати виконання звички та оновити streak."""
    today = date.today().isoformat()

    async with get_connection() as db:
        cursor = await db.execute(
            """
            INSERT INTO habit_logs (goal_id, user_id, date, status, notes)
            VALUES (?, ?, ?, ?, ?)
            ON CONFLICT(goal_id, date) DO UPDATE SET status = ?, notes = ?
            """,
            (goal_id, user_id, today, status, notes, status, notes)
        )
        await db.commit()
        lastrowid = cursor.lastrowid

    await _update_habit_streak(goal_id, user_id)
    return lastrowid


async def unlog_habit(goal_id: int, user_id: int) -> bool:
    """Видалити лог звички за сьогодні."""
    today = date.today().isoformat()

    async with get_connection() as db:
        cursor = await db.execute(
            "DELETE FROM habit_logs WHERE goal_id = ? AND user_id = ? AND date = ?",
            (goal_id, user_id, today)
        )
        await db.commit()
        success = cursor.rowcount > 0

    if success:
        await _update_habit_streak(goal_id, user_id)

    return success


async def get_habit_today_status(habit_id: int, user_id: int = None) -> Optional[str]:
    """Перевірити статус звички сьогодні: 'done', 'skipped', або None."""
    today = date.today().isoformat()
    async with get_connection() as db:
        cursor = await db.execute(
            "SELECT status FROM habit_logs WHERE goal_id = ? AND date = ?",
            (habit_id, today)
        )
        row = await cursor.fetchone()
        return row['status'] if row else None


async def _update_habit_streak(goal_id: int, user_id: int) -> None:
    """
    Розрахунок streak.
    done/skipped → streak++, missed або пропуск без логу → streak = 0.
    """
    async with get_connection() as db:
        cursor = await db.execute(
            """
            SELECT date, status FROM habit_logs
            WHERE goal_id = ?
            ORDER BY date DESC
            LIMIT 365
            """,
            (goal_id,)
        )
        logs = await cursor.fetchall()

        if not logs:
            await db.execute(
                "UPDATE goals SET current_streak = 0 WHERE id = ?",
                (goal_id,)
            )
            await db.commit()
            return

        current_streak = 0
        check_date = date.today()

        for log in logs:
            log_date = date.fromisoformat(log['date'])
            if log_date == check_date:
                if log['status'] in ('done', 'skipped'):
                    current_streak += 1
                    check_date -= timedelta(days=1)
                else:
                    break
            elif log_date < check_date:
                break

        cursor = await db.execute(
            "SELECT longest_streak FROM goals WHERE id = ?",
            (goal_id,)
        )
        row = await cursor.fetchone()
        longest = row['longest_streak'] if row else 0
        new_longest = max(longest, current_streak)

        await db.execute(
            "UPDATE goals SET current_streak = ?, longest_streak = ? WHERE id = ?",
            (current_streak, new_longest, goal_id)
        )
        await db.commit()

    # Якщо звичка належить проєкту — оновити прогрес
    goal = await get_goal_by_id(goal_id, user_id)
    if goal and goal.get('parent_id'):
        await recalculate_project_progress(goal['parent_id'], user_id)


async def get_habit_logs(goal_id: int, user_id: int, days: int = 30) -> List[Dict[str, Any]]:
    """Отримати логи звички за останні N днів."""
    since_date = (date.today() - timedelta(days=days)).isoformat()
    async with get_connection() as db:
        cursor = await db.execute(
            """
            SELECT * FROM habit_logs
            WHERE goal_id = ? AND user_id = ? AND date >= ?
            ORDER BY date DESC
            """,
            (goal_id, user_id, since_date)
        )
        rows = await cursor.fetchall()
        return [dict(row) for row in rows]


async def get_habit_stats(goal_id: int, user_id: int) -> Dict[str, Any]:
    """Статистика звички."""
    month_start = date.today().replace(day=1).isoformat()
    async with get_connection() as db:
        cursor = await db.execute(
            """
            SELECT
                COUNT(*) as total,
                SUM(CASE WHEN status = 'done' THEN 1 ELSE 0 END) as done,
                SUM(CASE WHEN status = 'skipped' THEN 1 ELSE 0 END) as skipped
            FROM habit_logs
            WHERE goal_id = ? AND date >= ?
            """,
            (goal_id, month_start)
        )
        month = await cursor.fetchone()

        cursor = await db.execute(
            "SELECT COUNT(*) as total FROM habit_logs WHERE goal_id = ? AND status = 'done'",
            (goal_id,)
        )
        total = await cursor.fetchone()

    month_total = month['total'] or 0
    month_done = month['done'] or 0

    return {
        'month_total': month_total,
        'month_done': month_done,
        'month_rate': int(month_done / month_total * 100) if month_total > 0 else 0,
        'total_done': total['total'] or 0
    }


# ╔════════════════════════════════════════════════════════════════════════════╗
# ║                            GOAL ENTRIES                                      ║
# ╚════════════════════════════════════════════════════════════════════════════╝

async def add_goal_entry(goal_id: int, user_id: int, value: float, notes: str = None) -> int:
    """Додати запис для Target/Metric."""
    today = date.today().isoformat()

    async with get_connection() as db:
        cursor = await db.execute(
            """
            INSERT INTO goal_entries (goal_id, user_id, date, value, notes)
            VALUES (?, ?, ?, ?, ?)
            """,
            (goal_id, user_id, today, value, notes)
        )
        await db.commit()
        lastrowid = cursor.lastrowid

    await _update_target_progress(goal_id, user_id)
    return lastrowid


async def _update_target_progress(goal_id: int, user_id: int) -> None:
    """Оновлює прогрес Target цілі."""
    goal = await get_goal_by_id(goal_id, user_id)

    if not goal or goal['goal_type'] != 'target' or not goal.get('target_value'):
        return

    async with get_connection() as db:
        cursor = await db.execute(
            "SELECT SUM(value) as total FROM goal_entries WHERE goal_id = ?",
            (goal_id,)
        )
        row = await cursor.fetchone()
        total = row['total'] or 0

        progress = min(100, int((total / goal['target_value']) * 100))

        await db.execute(
            "UPDATE goals SET current_value = ?, progress = ? WHERE id = ?",
            (total, progress, goal_id)
        )
        await db.commit()

    if goal.get('parent_id'):
        await recalculate_project_progress(goal['parent_id'], user_id)


async def get_goal_entries(goal_id: int, user_id: int, days: int = 30) -> List[Dict[str, Any]]:
    """Отримати записи цілі за останні N днів."""
    since_date = (date.today() - timedelta(days=days)).isoformat()
    async with get_connection() as db:
        cursor = await db.execute(
            """
            SELECT * FROM goal_entries
            WHERE goal_id = ? AND user_id = ? AND date >= ?
            ORDER BY date DESC
            """,
            (goal_id, user_id, since_date)
        )
        rows = await cursor.fetchall()
        return [dict(row) for row in rows]


# ╔════════════════════════════════════════════════════════════════════════════╗
# ║                              STATISTICS                                      ║
# ╚════════════════════════════════════════════════════════════════════════════╝

async def get_tasks_stats(user_id: int) -> Dict[str, Any]:
    """Статистика задач."""
    today = date.today().isoformat()

    async with get_connection() as db:
        cursor = await db.execute(
            "SELECT COUNT(*) FROM tasks WHERE user_id = ? AND is_completed = 0 AND is_recurring = 0",
            (user_id,)
        )
        active = (await cursor.fetchone())[0]

        cursor = await db.execute(
            "SELECT COUNT(*) FROM tasks WHERE user_id = ? AND is_completed = 1 AND DATE(completed_at) = ?",
            (user_id, today)
        )
        completed_today = (await cursor.fetchone())[0]

        cursor = await db.execute(
            """
            SELECT COUNT(*) FROM tasks
            WHERE user_id = ? AND is_completed = 0 AND is_recurring = 0
              AND deadline IS NOT NULL AND DATE(deadline) < ?
            """,
            (user_id, today)
        )
        overdue = (await cursor.fetchone())[0]

    return {
        'active': active,
        'completed_today': completed_today,
        'overdue': overdue
    }


async def get_goals_stats(user_id: int) -> Dict[str, Any]:
    """Статистика цілей."""
    async with get_connection() as db:
        cursor = await db.execute(
            """
            SELECT
                goal_type,
                COUNT(*) as total,
                SUM(CASE WHEN status = 'active' THEN 1 ELSE 0 END) as active,
                SUM(CASE WHEN status = 'completed' THEN 1 ELSE 0 END) as completed
            FROM goals WHERE user_id = ? GROUP BY goal_type
            """,
            (user_id,)
        )
        rows = await cursor.fetchall()

    stats = {'by_type': {}, 'total': 0, 'active': 0, 'completed': 0}
    for row in rows:
        stats['by_type'][row['goal_type']] = dict(row)
        stats['total'] += row['total']
        stats['active'] += row['active']
        stats['completed'] += row['completed']

    return stats


# ╔════════════════════════════════════════════════════════════════════════════╗
# ║                           TODAY SCHEDULE                                     ║
# ╚════════════════════════════════════════════════════════════════════════════╝

async def get_today_schedule(user_id: int) -> Dict[str, Any]:
    """Повний розклад на сьогодні."""
    today = date.today()
    weekday = today.isoweekday()

    schedule = {
        'date': today.isoformat(),
        'weekday': weekday,
        'recurring_tasks': [],
        'one_time_tasks': [],
        'habits': [],
        'timeline': []
    }

    # 1. Recurring tasks
    recurring = await get_recurring_tasks_for_weekday(user_id, weekday)
    for task in recurring:
        occ = await get_or_create_occurrence(task['id'], user_id, today)
        schedule['recurring_tasks'].append({**task, 'occurrence': occ})

    # 2. One-time tasks
    schedule['one_time_tasks'] = await get_tasks_today(user_id)

    # 3. Habits
    schedule['habits'] = await get_habits_today(user_id)

    # 4. Build timeline
    timeline = []

    for item in schedule['recurring_tasks']:
        if item['occurrence']['status'] != 'skipped':
            timeline.append({
                'type': 'recurring_task',
                'id': item['id'],
                'title': item['title'],
                'time': item.get('scheduled_time'),
                'end_time': item.get('scheduled_end'),
                'occurrence': item['occurrence'],
                'is_fixed': item.get('is_fixed', 0),
                'goal_id': item.get('goal_id'),
                'goal_title': item.get('goal_title'),
            })

    for task in schedule['one_time_tasks']:
        timeline.append({
            'type': 'task',
            'id': task['id'],
            'title': task['title'],
            'time': task.get('scheduled_time'),
            'priority': task.get('priority', 2),
            'goal_id': task.get('goal_id'),
            'goal_title': task.get('goal_title'),
            'deadline': task.get('deadline'),
            'is_completed': task.get('is_completed', 0),
        })

    for habit in schedule['habits']:
        timeline.append({
            'type': 'habit',
            'id': habit['id'],
            'title': habit['title'],
            'time': habit.get('reminder_time'),
            'duration': habit.get('duration_minutes'),
            'streak': habit.get('current_streak', 0),
            'today_status': habit.get('today_status'),
            'parent_id': habit.get('parent_id'),
        })

    timeline.sort(key=lambda x: x.get('time') or '99:99')
    schedule['timeline'] = timeline

    return schedule
