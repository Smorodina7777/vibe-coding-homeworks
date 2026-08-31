"""Работа с SQLite-базой задач Telegram-бота."""

import sqlite3
from datetime import datetime
from pathlib import Path

DB_PATH = Path(__file__).with_name("tasks.db")


def get_connection() -> sqlite3.Connection:
    """Открывает соединение с локальной базой данных."""
    return sqlite3.connect(DB_PATH)


def init_db() -> None:
    """Создаёт таблицу задач, если она ещё не существует."""
    with get_connection() as connection:
        connection.execute(
            """
            CREATE TABLE IF NOT EXISTS tasks (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                text TEXT NOT NULL,
                user TEXT NOT NULL,
                created_at TEXT NOT NULL,
                status TEXT NOT NULL DEFAULT 'Новая',
                category TEXT NOT NULL DEFAULT 'Без категории'
            )
            """
        )


def add_task(text: str, user: str) -> None:
    """Сохраняет новую задачу вместе с автором и временем создания."""
    with get_connection() as connection:
        connection.execute(
            "INSERT INTO tasks (text, user, created_at) VALUES (?, ?, ?)",
            (text, user, datetime.now().strftime("%Y-%m-%d %H:%M:%S")),
        )


def get_tasks(user: str) -> list[tuple]:
    """Возвращает задачи пользователя в порядке добавления."""
    with get_connection() as connection:
        return connection.execute(
            "SELECT id, text, created_at, status, category FROM tasks WHERE user = ? ORDER BY id",
            (user,),
        ).fetchall()
