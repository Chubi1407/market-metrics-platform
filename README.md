# Market Metrics API

A FastAPI service that serves economic time series (interest rates, inflation, unemployment and more) from the Federal Reserve's FRED database, with a SQLite cache so repeat requests don't hit FRED.

**Status:** backend working, dashboard not started yet.

## Endpoints

| Method | Path | What it returns |
|---|---|---|
| GET | `/health` | `{"ok": true}` |
| GET | `/series/{series_id}?limit=500&force_refresh=false` | The latest points for a FRED series, for example `CPIAUCSL` or `UNRATE` |

## How it works

1. A request comes in for a series.
2. If the cached copy in SQLite is newer than `CACHE_TTL_HOURS` (24 by default), it's served from the cache.
3. Otherwise the API pulls the series from FRED with `fredapi`, saves it, and returns it.

## Run it

You need Python 3.11+ and a free [FRED API key](https://fred.stlouisfed.org/docs/api/api_key.html).

```bash
git clone https://github.com/Chubi1407/market-metrics-platform.git
cd market-metrics-platform/backend
python -m venv .venv && source .venv/bin/activate   # Windows: .venv\Scripts\activate
pip install -r requirements.txt
cp .env.example .env   # then add your FRED API key
uvicorn app.main:app --reload
```

Open http://localhost:8000/docs to try the endpoints.

## Next

- Add pytest tests for the cache and the endpoints
- Add calculated metrics (year-over-year change, moving averages)
- Add a dashboard that charts several series together
- Deploy the API
