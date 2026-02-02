from __future__ import annotations

import json
import sqlite3
import time
import uuid
from typing import Any

from .config import settings

SCHEMA_SQL = """
CREATE TABLE IF NOT EXISTS tasks (
  task_id TEXT PRIMARY KEY,
  created_at INTEGER,
  request_json TEXT
);

CREATE TABLE IF NOT EXISTS events (
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  task_id TEXT,
  ts INTEGER,
  type TEXT,
  payload_json TEXT
);

CREATE TABLE IF NOT EXISTS reports (
  task_id TEXT PRIMARY KEY,
  ts INTEGER,
  report_json TEXT
);
"""


def connect() -> sqlite3.Connection:
    conn = sqlite3.connect(settings.db_path)
    conn.execute("PRAGMA journal_mode=WAL;")
    return conn


def init_db() -> None:
    conn = connect()
    try:
        conn.executescript(SCHEMA_SQL)
        conn.commit()
    finally:
        conn.close()


def new_task(request: dict[str, Any]) -> str:
    task_id = str(uuid.uuid4())
    conn = connect()
    try:
        conn.execute(
            "INSERT INTO tasks(task_id, created_at, request_json) VALUES (?,?,?)",
            (task_id, int(time.time()), json.dumps(request, ensure_ascii=False)),
        )
        conn.commit()
    finally:
        conn.close()
    return task_id


def log_event(task_id: str, event_type: str, payload: dict[str, Any]) -> None:
    conn = connect()
    try:
        conn.execute(
            "INSERT INTO events(task_id, ts, type, payload_json) VALUES (?,?,?,?)",
            (task_id, int(time.time()), event_type, json.dumps(payload, ensure_ascii=False)),
        )
        conn.commit()
    finally:
        conn.close()


def save_report(task_id: str, report: dict[str, Any]) -> None:
    conn = connect()
    try:
        conn.execute(
            "INSERT OR REPLACE INTO reports(task_id, ts, report_json) VALUES (?,?,?)",
            (task_id, int(time.time()), json.dumps(report, ensure_ascii=False)),
        )
        conn.commit()
    finally:
        conn.close()


def get_report(task_id: str) -> dict[str, Any] | None:
    conn = connect()
    try:
        row = conn.execute(
            "SELECT report_json FROM reports WHERE task_id=?", (task_id,)
        ).fetchone()
        return json.loads(row[0]) if row else None
    finally:
        conn.close()
