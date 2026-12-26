"""Live weather: Open-Meteo to PostgreSQL. The Windows task runs this about every 15 minutes.

    python -m Automation.live_weather            one ingestion, then the hourly SQLite copy when it is due
    python -m Automation.live_weather --status   prints how fresh the database is

One run either stores a complete, checked answer for every city or changes no weather row.
Exit codes: 0 stored, 1 failed and logged, 2 another run is active.
"""
from __future__ import annotations

import argparse
import datetime as dt
import json
import logging
import logging.handlers
import math
import sys
import time
import uuid

import pandas as pd
from sqlalchemy import create_engine, text
from sqlalchemy.engine import URL, Engine

from Automation import config, secrets_store
from Automation.safe_io import Lock, RunActive
from Extraction.weather import get_json

log = logging.getLogger("i360.live")
IST = dt.timezone(dt.timedelta(hours=5, minutes=30))
CURRENT = {"temperature_2m": "temperature_c", "apparent_temperature": "feels_like_c", "relative_humidity_2m": "humidity_pct", "precipitation": "rain_mm", "weather_code": "weather_code", "wind_speed_10m": "wind_kmh"}
HOURLY = {"temperature_2m": "temperature_c", "precipitation": "rain_mm", "relative_humidity_2m": "humidity_pct", "wind_speed_10m": "wind_kmh", "weather_code": "weather_code"}
LIMITS = {"temperature_c": (-60, 60), "feels_like_c": (-80, 80), "humidity_pct": (0, 100), "rain_mm": (0, 500), "wind_kmh": (0, 400), "weather_code": (0, 99)}


class BadAnswer(ValueError):
    """The service answered, but the answer is incomplete or impossible."""


def cities() -> pd.DataFrame:
    c = pd.read_csv(config.SOURCES / "city_indicators.csv", encoding="utf-8-sig")
    return c[c.weather_city == 1][["city", "latitude", "longitude"]].reset_index(drop=True)


def engine(cfg: dict, user: str | None = None, password: str | None = None) -> Engine:
    p = cfg["postgres"]; user = user or p["ingest_user"]
    password = password if password is not None else secrets_store.load(user)
    if password is None:
        raise RuntimeError("no database password is stored. Run 9_setup_postgresql.bat once")
    return create_engine(URL.create("postgresql+psycopg2", user, password, p["host"], p["port"], p["database"]), future=True,
                         connect_args={"connect_timeout": 10, "options": "-c statement_timeout=30000 -c lock_timeout=10000", "application_name": "Instamart 360 weather"})


def number(v, name: str, where: str, required: bool = False):
    if v is None:
        if required: raise BadAnswer(f"{where}: {name} is missing")
        return None
    if isinstance(v, bool) or not isinstance(v, (int, float)) or not math.isfinite(v):
        raise BadAnswer(f"{where}: {name} is not a number")
    lo, hi = LIMITS[name]
    if not lo <= v <= hi: raise BadAnswer(f"{where}: {name} {v} is outside {lo} to {hi}")
    return v


def moment(s: str) -> dt.datetime:
    return dt.datetime.fromisoformat(s).replace(tzinfo=IST)


def parse(payload, places: pd.DataFrame, now: dt.datetime) -> tuple[list[dict], list[dict], list[dict]]:
    """Returns current rows, past hours and forecast hours. Raises BadAnswer when any city is missing or wrong."""
    blocks = payload if isinstance(payload, list) else [payload]
    if len(blocks) != len(places): raise BadAnswer(f"expected {len(places)} cities, received {len(blocks)}")
    cur, past, future = [], [], []
    for place, b in zip(places.itertuples(), blocks):
        try:
            # the answer has no city names, so the position on the map is checked
            if abs(b["latitude"] - place.latitude) > 0.5 or abs(b["longitude"] - place.longitude) > 0.5: raise BadAnswer(f"{place.city}: the answer is for another place")
            c, h = b["current"], b["hourly"]
            observed = moment(c["time"])
            if observed > now + dt.timedelta(minutes=30): raise BadAnswer(f"{place.city}: current time lies in the future")
            cur.append({"city": place.city, "observed_at": observed, **{t: number(c.get(s), t, place.city, t == "temperature_c") for s, t in CURRENT.items()}})
            n = len(h["time"])
            if n < 24 or any(len(h[s]) != n for s in HOURLY): raise BadAnswer(f"{place.city}: hourly lists have different lengths")
            if len(set(h["time"])) != n: raise BadAnswer(f"{place.city}: an hour is repeated")
            for i, t in enumerate(h["time"]):
                row = {"city": place.city, "hour_at": moment(t), **{k: number(h[s][i], k, f"{place.city} {t}") for s, k in HOURLY.items()}}
                if row["temperature_c"] is None: continue  # an hour without a value is left out, not filled in
                (past if row["hour_at"] <= now else future).append(row)
        except (KeyError, TypeError) as exc:
            raise BadAnswer(f"{place.city}: field {exc} is missing or has the wrong form") from exc
    if not past: raise BadAnswer("the answer holds no past hour")
    return cur, past, future


def fetch(cfg: dict, places: pd.DataFrame, get=get_json):
    w = cfg["weather"]
    return get(w["endpoint"], {"latitude": ",".join(map(str, places.latitude)), "longitude": ",".join(map(str, places.longitude)), "current": ",".join(CURRENT), "hourly": ",".join(HOURLY),
                               "past_days": w["past_days"], "forecast_days": 3, "timezone": w["timezone"]}, cfg["http"])


VALUES = ["temperature_c", "rain_mm", "humidity_pct", "wind_kmh", "weather_code"]
SAME = " AND ".join(f"weather_history.{v} IS NOT DISTINCT FROM excluded.{v}" for v in VALUES)


def store(conn, places, cur, past, future, at: dt.datetime) -> tuple[int, int]:
    """All rows of one run in the caller's transaction. Returns inserted and changed history rows."""
    conn.execute(text("INSERT INTO instamart.weather_city (city, latitude, longitude) VALUES (:city, :latitude, :longitude) ON CONFLICT (city) DO UPDATE SET latitude = excluded.latitude, longitude = excluded.longitude"), places.to_dict("records"))
    conn.execute(text("""INSERT INTO instamart.weather_current (city, observed_at, temperature_c, feels_like_c, humidity_pct, rain_mm, weather_code, wind_kmh, ingested_at)
        VALUES (:city, :observed_at, :temperature_c, :feels_like_c, :humidity_pct, :rain_mm, :weather_code, :wind_kmh, :at)
        ON CONFLICT (city) DO UPDATE SET observed_at = excluded.observed_at, temperature_c = excluded.temperature_c, feels_like_c = excluded.feels_like_c, humidity_pct = excluded.humidity_pct,
          rain_mm = excluded.rain_mm, weather_code = excluded.weather_code, wind_kmh = excluded.wind_kmh, ingested_at = excluded.ingested_at, updated_at = clock_timestamp()
        WHERE excluded.observed_at >= weather_current.observed_at"""), [{**r, "at": at} for r in cur])
    kinds = {"temperature_c": "double precision", "rain_mm": "double precision", "humidity_pct": "double precision", "wind_kmh": "double precision", "weather_code": "integer"}
    result = conn.execute(text(f"""INSERT INTO instamart.weather_history (city, hour_at, {', '.join(VALUES)}, first_ingested_at)
        SELECT city, hour_at, {', '.join(VALUES)}, :at FROM jsonb_to_recordset(CAST(:rows AS jsonb)) AS r(city text, hour_at timestamptz, {', '.join(f'{k} {v}' for k, v in kinds.items())})
        ON CONFLICT (city, hour_at) DO UPDATE SET {', '.join(f'{v} = excluded.{v}' for v in VALUES)}, updated_at = clock_timestamp() WHERE NOT ({SAME})
        RETURNING (xmax = 0) AS is_new"""), {"at": at, "rows": json.dumps(past, default=str)}).scalars().all()
    added = sum(result)
    conn.execute(text("DELETE FROM instamart.weather_forecast"))  # inside the transaction, so a reader never sees it empty
    if future:
        conn.execute(text(f"INSERT INTO instamart.weather_forecast (city, hour_at, {', '.join(VALUES)}, ingested_at) VALUES (:city, :hour_at, {', '.join(':' + v for v in VALUES)}, :at)"), [{**r, "at": at} for r in future])
    return added, len(result) - added


def record(e: Engine, row: dict) -> None:
    with e.begin() as c:
        c.execute(text("""INSERT INTO instamart.weather_ingestion_log (run_id, started_at, finished_at, status, api_attempts, api_seconds, rows_inserted, rows_updated, source_time, message)
            VALUES (:run_id, :started_at, clock_timestamp(), :status, :attempts, :seconds, :added, :changed, :source, :message)"""), row)


def ingest(cfg: dict, e: Engine, get=get_json) -> bool:
    """One complete ingestion. A failure is logged in the database when it can be reached, and always in the file."""
    now = dt.datetime.now(dt.timezone.utc)
    row = {"run_id": now.strftime("%Y%m%dT%H%M%SZ-") + uuid.uuid4().hex[:4], "started_at": now, "status": "FAILED", "attempts": 0, "seconds": None, "added": 0, "changed": 0, "source": None, "message": None}
    t = time.time()
    try:
        places = cities()
        try:
            payload, row["attempts"] = fetch(cfg, places, get)
        except RuntimeError:
            row["attempts"] = cfg["http"]["max_attempts"]; raise
        row["seconds"] = round(time.time() - t, 2)
        at = dt.datetime.now(dt.timezone.utc)
        cur, past, future = parse(payload, places, at)
        with e.begin() as conn:
            row["added"], row["changed"] = store(conn, places, cur, past, future, at)
        row["status"], row["source"] = "SUCCESS", max(r["observed_at"] for r in cur)
    except Exception as exc:
        row.update(message=f"{type(exc).__name__}: {str(exc).splitlines()[0][:300]}", added=0, changed=0)
    try:
        record(e, row)
    except Exception as exc:
        log.error("the database log could not be written: %s: %s", type(exc).__name__, str(exc).splitlines()[0][:200]); 
        if row["status"] == "SUCCESS": log.info("weather rows were stored before that")
    if row["status"] == "SUCCESS":
        log.info("SUCCESS model time %s, %s new and %s changed hours, API %.1f s, total %.1f s", row["source"].astimezone(IST).strftime("%H:%M"), row["added"], row["changed"], row["seconds"], time.time() - t)
    else:
        log.error("FAILED after %s API attempt(s): %s", row["attempts"], row["message"])
    return row["status"] == "SUCCESS"


def sqlite_due(minutes: int = 55) -> bool:
    f = config.PROCESSED / "fact_weather_hourly.csv"
    return not f.exists() or time.time() - f.stat().st_mtime > minutes * 60


def status(e: Engine) -> dict:
    with e.connect() as c:
        return dict(c.execute(text("SELECT * FROM instamart.vw_pipeline_status")).mappings().one())


def main(argv=None) -> int:
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--status", action="store_true"); p.add_argument("--no-sqlite", action="store_true")
    a = p.parse_args(argv)
    config.LOGS.mkdir(parents=True, exist_ok=True)
    handlers = [logging.handlers.RotatingFileHandler(config.LOGS / "live_weather.log", maxBytes=500_000, backupCount=2, encoding="utf-8")]
    if sys.stdout is not None: handlers.append(logging.StreamHandler(sys.stdout))
    for h in handlers: h.setFormatter(logging.Formatter("%(asctime)s %(levelname)s %(message)s"))
    log.handlers[:] = handlers; log.setLevel(logging.INFO); log.propagate = False
    cfg = config.load()
    if a.status:
        for k, v in status(engine(cfg)).items(): print(f"{k:24}{v}")
        return 0
    try:
        with Lock(config.LOGS / "live_weather.lock", max_age=280):
            try:
                good = ingest(cfg, engine(cfg))
            except Exception as exc:
                log.error("FAILED before the first step: %s: %s", type(exc).__name__, str(exc).splitlines()[0][:200]); good = False
    except RunActive as exc:
        log.warning("start refused: %s", exc); return 2
    if not a.no_sqlite and sqlite_due():  # the SQLite history and the CSV files go on as before, once an hour
        from Automation import run_pipeline
        try:
            run_pipeline.main(["--weather-only"])
        except SystemExit:
            pass
    return 0 if good else 1


if __name__ == "__main__":
    raise SystemExit(main())
