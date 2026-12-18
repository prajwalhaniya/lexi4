import sqlite3
from collections.abc import Iterable, Iterator
from contextlib import contextmanager
from datetime import datetime

from lexi4.config import database_path
from lexi4.models import DailyTask, Learner, PlannedDay, Subscription

DEFAULT_REMINDER_TIME = "09:00"

SCHEMA = """
CREATE TABLE IF NOT EXISTS skills (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT,
    email TEXT NOT NULL,
    phone TEXT,
    skill TEXT NOT NULL,
    skill_reminder_time TEXT NOT NULL,
    created_at DATETIME,
    updated_at DATETIME,
    stop_sending BOOLEAN DEFAULT 0
);

CREATE TABLE IF NOT EXISTS daily_tasks (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id TEXT NOT NULL,
    skill TEXT NOT NULL,
    month INTEGER,
    week INTEGER,
    day INTEGER,
    topic TEXT,
    task TEXT,
    hours INTEGER,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    completed BOOLEAN DEFAULT 0,
    newsletter TEXT,
    skill_id INTEGER
);
"""

TASK_COLUMNS = "id, skill_id, skill, day, topic, task, hours, newsletter"


def init_database() -> None:
    database_path().parent.mkdir(parents=True, exist_ok=True)
    with connect() as connection:
        connection.executescript(SCHEMA)


@contextmanager
def connect() -> Iterator[sqlite3.Connection]:
    connection = sqlite3.connect(database_path())
    connection.row_factory = sqlite3.Row
    try:
        yield connection
        connection.commit()
    finally:
        connection.close()


def create_subscription(*, email: str, skill: str, subscriber_name: str | None) -> int:
    now = _timestamp_now()
    with connect() as connection:
        cursor = connection.execute(
            """
            INSERT INTO skills (name, email, skill, skill_reminder_time, created_at, updated_at)
            VALUES (?, ?, ?, ?, ?, ?)
            """,
            (subscriber_name, email, skill, DEFAULT_REMINDER_TIME, now, now),
        )
        return cursor.lastrowid


def find_subscription_id(*, email: str, skill: str) -> int | None:
    with connect() as connection:
        row = connection.execute(
            "SELECT id FROM skills WHERE email = ? AND skill = ?", (email, skill)
        ).fetchone()
    return row["id"] if row else None


def list_subscriptions() -> list[Subscription]:
    with connect() as connection:
        rows = connection.execute(
            """
            SELECT skills.id, skills.name, skills.email, skills.skill, skills.stop_sending,
                   COUNT(daily_tasks.id) AS days_total,
                   COALESCE(SUM(daily_tasks.completed), 0) AS days_sent
            FROM skills
            LEFT JOIN daily_tasks ON daily_tasks.skill_id = skills.id
            GROUP BY skills.id
            ORDER BY skills.id
            """
        ).fetchall()
    return [_subscription_from_row(row) for row in rows]


def get_subscription_email(subscription_id: int) -> str:
    with connect() as connection:
        row = connection.execute("SELECT email FROM skills WHERE id = ?", (subscription_id,)).fetchone()
    if row is None:
        raise LookupError(f"Subscription {subscription_id} does not exist")
    return row["email"]


def list_active_subscription_ids() -> list[int]:
    with connect() as connection:
        rows = connection.execute("SELECT id FROM skills WHERE stop_sending = 0").fetchall()
    return [row["id"] for row in rows]


def stop_subscription(subscription_id: int) -> None:
    with connect() as connection:
        cursor = connection.execute(
            "UPDATE skills SET stop_sending = 1, updated_at = ? WHERE id = ?",
            (_timestamp_now(), subscription_id),
        )
    if cursor.rowcount == 0:
        raise LookupError(f"Subscription {subscription_id} does not exist")


def has_syllabus(subscription_id: int) -> bool:
    with connect() as connection:
        row = connection.execute(
            "SELECT 1 FROM daily_tasks WHERE skill_id = ? LIMIT 1", (subscription_id,)
        ).fetchone()
    return row is not None


def insert_syllabus(learner: Learner, subscription_id: int, planned_days: Iterable[PlannedDay]) -> None:
    with connect() as connection:
        connection.executemany(
            """
            INSERT INTO daily_tasks (user_id, skill, month, week, day, topic, task, hours, skill_id)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            [
                (
                    learner.user_id,
                    learner.skill,
                    planned_day.month,
                    planned_day.week,
                    planned_day.day,
                    planned_day.topic,
                    planned_day.task,
                    learner.hours_per_day,
                    subscription_id,
                )
                for planned_day in planned_days
            ],
        )


def find_next_pending_task(subscription_id: int) -> DailyTask | None:
    with connect() as connection:
        row = connection.execute(
            f"""
            SELECT {TASK_COLUMNS} FROM daily_tasks
            WHERE skill_id = ? AND completed = 0
            ORDER BY day ASC
            LIMIT 1
            """,
            (subscription_id,),
        ).fetchone()
    return _task_from_row(row) if row else None


def find_pending_tasks_without_newsletter(subscription_id: int, *, limit: int) -> list[DailyTask]:
    with connect() as connection:
        rows = connection.execute(
            f"""
            SELECT {TASK_COLUMNS} FROM daily_tasks
            WHERE skill_id = ? AND completed = 0 AND newsletter IS NULL
            ORDER BY day ASC
            LIMIT ?
            """,
            (subscription_id, limit),
        ).fetchall()
    return [_task_from_row(row) for row in rows]


def save_newsletter(task_id: int, newsletter_html: str) -> None:
    with connect() as connection:
        connection.execute("UPDATE daily_tasks SET newsletter = ? WHERE id = ?", (newsletter_html, task_id))


def mark_task_completed(task_id: int) -> None:
    with connect() as connection:
        connection.execute("UPDATE daily_tasks SET completed = 1 WHERE id = ?", (task_id,))


def _subscription_from_row(row: sqlite3.Row) -> Subscription:
    return Subscription(
        id=row["id"],
        subscriber_name=row["name"],
        email=row["email"],
        skill=row["skill"],
        is_stopped=bool(row["stop_sending"]),
        days_sent=row["days_sent"],
        days_total=row["days_total"],
    )


def _task_from_row(row: sqlite3.Row) -> DailyTask:
    return DailyTask(
        id=row["id"],
        subscription_id=row["skill_id"],
        skill=row["skill"],
        day=row["day"],
        topic=row["topic"],
        task=row["task"],
        hours=row["hours"],
        newsletter_html=row["newsletter"],
    )


def _timestamp_now() -> str:
    return datetime.now().isoformat(sep=" ")
