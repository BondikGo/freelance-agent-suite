"""Light wrapper around SQLite for logging agent activity."""

import sqlite3
from typing import Any, Dict

DB_PATH = "agent_state.db"


def init_db(path: str = DB_PATH):
    conn = sqlite3.connect(path)
    c = conn.cursor()
    c.execute(
        """
        CREATE TABLE IF NOT EXISTS jobs (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            source TEXT,
            job_id TEXT,
            title TEXT,
            score REAL,
            status TEXT,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
        """
    )
    conn.commit()
    conn.close()


def log_job(job: Dict[str, Any], score: float, status: str, path: str = DB_PATH):
    conn = sqlite3.connect(path)
    c = conn.cursor()
    c.execute(
        "INSERT INTO jobs (source, job_id, title, score, status) VALUES (?, ?, ?, ?, ?)",
        (job.get("source"), job.get("id"), job.get("title"), score, status),
    )
    conn.commit()
    conn.close()
