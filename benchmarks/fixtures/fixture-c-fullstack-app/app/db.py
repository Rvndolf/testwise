from __future__ import annotations

import sqlite3


def init_db(db_path: str) -> sqlite3.Connection:
    conn = sqlite3.connect(db_path)
    conn.row_factory = sqlite3.Row
    conn.execute(
        """
        CREATE TABLE IF NOT EXISTS tasks (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            title TEXT NOT NULL,
            due_date TEXT NOT NULL DEFAULT '',
            approved INTEGER NOT NULL DEFAULT 0
        )
        """
    )
    conn.commit()
    return conn


def validate_task_title(title: str) -> str:
    cleaned = (title or "").strip()
    if not cleaned:
        raise ValueError("title is required")
    return cleaned


def create_task(conn: sqlite3.Connection, title: str, due_date: str = "") -> dict:
    cleaned = validate_task_title(title)
    cur = conn.execute(
        "INSERT INTO tasks (title, due_date, approved) VALUES (?, ?, 0)",
        (cleaned, due_date or ""),
    )
    conn.commit()
    row = conn.execute("SELECT id, title, due_date, approved FROM tasks WHERE id = ?", (cur.lastrowid,)).fetchone()
    return dict(row)


def approve_task(conn: sqlite3.Connection, task_id: int) -> dict | None:
    cur = conn.execute("UPDATE tasks SET approved = 1 WHERE id = ?", (task_id,))
    conn.commit()
    if cur.rowcount == 0:
        return None
    row = conn.execute("SELECT id, title, due_date, approved FROM tasks WHERE id = ?", (task_id,)).fetchone()
    return dict(row)


def list_tasks(conn: sqlite3.Connection) -> list[dict]:
    return [dict(r) for r in conn.execute("SELECT id, title, due_date, approved FROM tasks ORDER BY id").fetchall()]
