"""
BrowserPilot AI - Database Layer
Lightweight SQLite persistence for task history, memory, and reports metadata.
No ORM is used on purpose: the schema is small and this keeps the codebase
easy to audit end-to-end.
"""
import json
import sqlite3
import threading
from contextlib import contextmanager
from datetime import datetime
from typing import Any, Optional

from config import settings

_local = threading.local()

SCHEMA = """
CREATE TABLE IF NOT EXISTS tasks (
    id TEXT PRIMARY KEY,
    instruction TEXT NOT NULL,
    workflow TEXT NOT NULL,
    status TEXT NOT NULL DEFAULT 'pending',
    plan_json TEXT,
    result_json TEXT,
    error TEXT,
    created_at TEXT NOT NULL,
    updated_at TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS logs (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    task_id TEXT NOT NULL,
    timestamp TEXT NOT NULL,
    level TEXT NOT NULL DEFAULT 'info',
    message TEXT NOT NULL,
    FOREIGN KEY (task_id) REFERENCES tasks(id)
);

CREATE TABLE IF NOT EXISTS reports (
    id TEXT PRIMARY KEY,
    task_id TEXT NOT NULL,
    pdf_path TEXT,
    csv_path TEXT,
    json_path TEXT,
    created_at TEXT NOT NULL,
    FOREIGN KEY (task_id) REFERENCES tasks(id)
);

CREATE TABLE IF NOT EXISTS memory (
    key TEXT PRIMARY KEY,
    value_json TEXT NOT NULL,
    updated_at TEXT NOT NULL
);
"""


def get_connection() -> sqlite3.Connection:
    """Return a thread-local SQLite connection (SQLite connections are not
    safe to share across threads, and FastAPI can serve requests on
    different worker threads)."""
    if not hasattr(_local, "conn"):
        _local.conn = sqlite3.connect(settings.DB_PATH, check_same_thread=False)
        _local.conn.row_factory = sqlite3.Row
    return _local.conn


def init_db() -> None:
    conn = get_connection()
    conn.executescript(SCHEMA)
    conn.commit()


@contextmanager
def cursor():
    conn = get_connection()
    cur = conn.cursor()
    try:
        yield cur
        conn.commit()
    except Exception:
        conn.rollback()
        raise
    finally:
        cur.close()


def now_iso() -> str:
    return datetime.utcnow().isoformat()


# ---------------------------------------------------------------------------
# Task helpers
# ---------------------------------------------------------------------------

def create_task(task_id: str, instruction: str, workflow: str) -> None:
    ts = now_iso()
    with cursor() as cur:
        cur.execute(
            "INSERT INTO tasks (id, instruction, workflow, status, created_at, updated_at) "
            "VALUES (?, ?, ?, 'pending', ?, ?)",
            (task_id, instruction, workflow, ts, ts),
        )


def update_task(task_id: str, **fields: Any) -> None:
    if not fields:
        return
    fields["updated_at"] = now_iso()
    columns = ", ".join(f"{k} = ?" for k in fields)
    values = list(fields.values()) + [task_id]
    with cursor() as cur:
        cur.execute(f"UPDATE tasks SET {columns} WHERE id = ?", values)


def get_task(task_id: str) -> Optional[dict]:
    with cursor() as cur:
        cur.execute("SELECT * FROM tasks WHERE id = ?", (task_id,))
        row = cur.fetchone()
        return dict(row) if row else None


def list_tasks(limit: int = 50) -> list[dict]:
    with cursor() as cur:
        cur.execute("SELECT * FROM tasks ORDER BY created_at DESC LIMIT ?", (limit,))
        return [dict(r) for r in cur.fetchall()]


def delete_all_tasks() -> None:
    with cursor() as cur:
        cur.execute("DELETE FROM logs")
        cur.execute("DELETE FROM reports")
        cur.execute("DELETE FROM tasks")


# ---------------------------------------------------------------------------
# Log helpers
# ---------------------------------------------------------------------------

def add_log(task_id: str, message: str, level: str = "info") -> None:
    with cursor() as cur:
        cur.execute(
            "INSERT INTO logs (task_id, timestamp, level, message) VALUES (?, ?, ?, ?)",
            (task_id, now_iso(), level, message),
        )


def get_logs(task_id: str) -> list[dict]:
    with cursor() as cur:
        cur.execute("SELECT * FROM logs WHERE task_id = ? ORDER BY id ASC", (task_id,))
        return [dict(r) for r in cur.fetchall()]


# ---------------------------------------------------------------------------
# Report helpers
# ---------------------------------------------------------------------------

def save_report(report_id: str, task_id: str, pdf_path: str, csv_path: str, json_path: str) -> None:
    with cursor() as cur:
        cur.execute(
            "INSERT INTO reports (id, task_id, pdf_path, csv_path, json_path, created_at) "
            "VALUES (?, ?, ?, ?, ?, ?)",
            (report_id, task_id, pdf_path, csv_path, json_path, now_iso()),
        )


def list_reports(limit: int = 50) -> list[dict]:
    with cursor() as cur:
        cur.execute("SELECT * FROM reports ORDER BY created_at DESC LIMIT ?", (limit,))
        return [dict(r) for r in cur.fetchall()]


# ---------------------------------------------------------------------------
# Memory helpers (recent tasks / favorite sites / frequent searches)
# ---------------------------------------------------------------------------

def memory_get(key: str, default: Any = None) -> Any:
    with cursor() as cur:
        cur.execute("SELECT value_json FROM memory WHERE key = ?", (key,))
        row = cur.fetchone()
        return json.loads(row["value_json"]) if row else default


def memory_set(key: str, value: Any) -> None:
    with cursor() as cur:
        cur.execute(
            "INSERT INTO memory (key, value_json, updated_at) VALUES (?, ?, ?) "
            "ON CONFLICT(key) DO UPDATE SET value_json = excluded.value_json, updated_at = excluded.updated_at",
            (key, json.dumps(value), now_iso()),
        )
