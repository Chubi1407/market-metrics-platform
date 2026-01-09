import os
import sqlite3
from pathlib import Path

DB_PATH = Path(os.getenv("DB_PATH", "market_metrics.sqlite")).resolve()

def get_conn() -> sqlite3.Connection:
    conn = sqlite3.connect(DB_PATH, check_same_thread=False)
    conn.row_factory = sqlite3.Row
    return conn

def init_db() -> None:
    conn = get_conn()
    cur = conn.cursor()

    cur.execute("""
    CREATE TABLE IF NOT EXISTS series_points (
        series_id TEXT NOT NULL,
        date TEXT NOT NULL,
        value REAL,
        PRIMARY KEY (series_id, date)
    );
    """)

    cur.execute("""
    CREATE TABLE IF NOT EXISTS series_meta (
        series_id TEXT PRIMARY KEY,
        fetched_at TEXT NOT NULL
    );
    """)

    conn.commit()
    conn.close()
