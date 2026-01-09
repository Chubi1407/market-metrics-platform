import os
from datetime import datetime, timezone

import pandas as pd
from dotenv import load_dotenv
from fredapi import Fred

from .db import get_conn

load_dotenv()

CACHE_TTL_HOURS = int(os.getenv("CACHE_TTL_HOURS", "24"))

def _now_iso() -> str:
    return datetime.now(timezone.utc).isoformat()

def _is_fresh(fetched_at_iso: str) -> bool:
    fetched_at = datetime.fromisoformat(fetched_at_iso)
    age_hours = (datetime.now(timezone.utc) - fetched_at).total_seconds() / 3600
    return age_hours < CACHE_TTL_HOURS

def _fred_client() -> Fred:
    api_key = os.getenv("FRED_API_KEY")
    if not api_key:
        raise RuntimeError("Missing FRED_API_KEY. Put it in backend/.env")
    return Fred(api_key=api_key)

def get_series(series_id: str, limit: int = 500, force_refresh: bool = False) -> dict:
    conn = get_conn()
    cur = conn.cursor()

    cur.execute("SELECT fetched_at FROM series_meta WHERE series_id = ?", (series_id,))
    row = cur.fetchone()

    needs_refresh = force_refresh or row is None or not _is_fresh(row["fetched_at"])

    if needs_refresh:
        fred = _fred_client()
        s: pd.Series = fred.get_series(series_id)  # pandas Series indexed by date

        points = []
        for idx, val in s.items():
            date_str = pd.to_datetime(idx).date().isoformat()
            fval = None if pd.isna(val) else float(val)
            points.append((series_id, date_str, fval))

        cur.executemany(
            "INSERT OR REPLACE INTO series_points(series_id, date, value) VALUES (?, ?, ?)",
            points,
        )
        cur.execute(
            "INSERT OR REPLACE INTO series_meta(series_id, fetched_at) VALUES (?, ?)",
            (series_id, _now_iso()),
        )
        conn.commit()

    cur.execute("""
        SELECT date, value
        FROM series_points
        WHERE series_id = ?
        ORDER BY date DESC
        LIMIT ?
    """, (series_id, limit))
    rows = cur.fetchall()
    conn.close()

    out = [{"date": r["date"], "value": r["value"]} for r in rows][::-1]
    return {"series_id": series_id, "points": out, "cached": not needs_refresh}
