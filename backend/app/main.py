from fastapi import FastAPI, Query
from .db import init_db
from .fred_service import get_series

app = FastAPI(title="Market Metrics Platform API")

@app.on_event("startup")
def startup():
    init_db()

@app.get("/health")
def health():
    return {"ok": True}

@app.get("/series/{series_id}")
def series(
    series_id: str,
    limit: int = Query(500, ge=10, le=5000),
    force_refresh: bool = False
):
    return get_series(series_id=series_id, limit=limit, force_refresh=force_refresh)
