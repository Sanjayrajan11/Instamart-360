"""Failure tests of the live weather path. Values here are test fixtures. They run only against the temporary database in I360_TEST_PG."""
import copy
import datetime as dt
import os

import pytest
import requests
from sqlalchemy import create_engine, text

from Automation import config, db, live_weather as lw
from Extraction.weather import get_json

URL = os.environ.get("I360_TEST_PG")
needs_db = pytest.mark.skipif(not URL, reason="no temporary PostgreSQL database")
CFG = {**config.load(), "http": {"timeout_seconds": 1, "max_attempts": 2, "backoff_seconds": 0}}


def answer(shift=0.0, minutes_ago=5):
    now = dt.datetime.now(lw.IST); day = now.replace(hour=0, minute=0, second=0, microsecond=0) - dt.timedelta(days=1)
    hours = [(day + dt.timedelta(hours=i)).strftime("%Y-%m-%dT%H:%M") for i in range(96)]
    return [{"latitude": p.latitude, "longitude": p.longitude,
             "current": {"time": (now - dt.timedelta(minutes=minutes_ago)).strftime("%Y-%m-%dT%H:%M"), "temperature_2m": 20.0 + shift, "apparent_temperature": 21.0, "relative_humidity_2m": 50, "precipitation": 0.0, "weather_code": 1, "wind_speed_10m": 5.0},
             "hourly": {"time": hours, "temperature_2m": [20.0 + shift] * 96, "precipitation": [0.0] * 96, "relative_humidity_2m": [50] * 96, "wind_speed_10m": [5.0] * 96, "weather_code": [1] * 96}} for p in lw.cities().itertuples()]

give = lambda payload: (lambda *a, **k: (payload, 1))


@pytest.fixture
def e():
    x = create_engine(URL)
    with x.begin() as c: c.execute(text("DROP SCHEMA IF EXISTS instamart CASCADE"))
    for f in ("100_weather_schema.sql", "110_report_views.sql"): db.run_script(x, config.SQL / "postgresql" / f)
    yield x
    x.dispose()


def rows(e, table): return db.query(e, f"SELECT * FROM instamart.{table} ORDER BY 1, 2").to_csv()
def data(e): return [rows(e, t) for t in ("weather_current", "weather_history", "weather_forecast")]
def one(e, q): return db.query(e, q).iloc[0]


def bad(change):
    p = copy.deepcopy(answer(9)); change(p); return p

BAD = {
    "missing city": lambda p: p.pop(), "city in another place": lambda p: p.reverse(), "missing block": lambda p: p[3].pop("current"), "missing temperature": lambda p: p[2]["current"].update(temperature_2m=None),
    "text in place of a number": lambda p: p[1]["current"].update(temperature_2m="warm"), "impossible value": lambda p: p[0]["hourly"]["temperature_2m"].__setitem__(4, 900), "short list": lambda p: p[5]["hourly"]["precipitation"].pop(),
    "repeated hour": lambda p: p[4]["hourly"]["time"].__setitem__(1, p[4]["hourly"]["time"][0]), "time in the future": lambda p: p[0]["current"].update(time="2099-01-01T00:00"),
}

@pytest.mark.parametrize("name", BAD)
def test_a_wrong_answer_is_refused_before_the_database(name):
    with pytest.raises(lw.BadAnswer): lw.parse(bad(BAD[name]), lw.cities(), dt.datetime.now(dt.timezone.utc))

@needs_db
def test_good_run_and_duplicates(e):
    assert lw.ingest(CFG, e, give(answer()))
    n = one(e, "SELECT count(*) AS n FROM instamart.weather_history").n
    a = one(e, "SELECT * FROM instamart.weather_ingestion_log")
    assert a.status == "SUCCESS" and a.rows_inserted == n and n >= 7 * 24
    assert lw.ingest(CFG, e, give(answer()))  # the same hours again
    b = one(e, "SELECT * FROM instamart.weather_ingestion_log ORDER BY started_at DESC")
    assert one(e, "SELECT count(*) AS n FROM instamart.weather_history").n - n in (0, 7) and b.rows_updated == 0
    assert lw.ingest(CFG, e, give(answer(1)))  # corrected values replace the old ones
    assert one(e, "SELECT min(temperature_c) AS t FROM instamart.weather_history").t == 21 and one(e, "SELECT count(*) AS n FROM instamart.weather_current").n == 7
    s = lw.status(e); assert s["Freshness"] == "Fresh" and s["Cities"] == 7 and s["Failures 24h"] == 0
    v = db.query(e, 'SELECT "City", "Hour", count(*) AS n FROM instamart.vw_live_hourly GROUP BY 1, 2'); assert v.n.max() == 1 and set(db.query(e, 'SELECT DISTINCT "Period" AS p FROM instamart.vw_live_hourly').p) == {"Past", "Forecast"}

@needs_db
@pytest.mark.parametrize("name", ["missing city", "text in place of a number", "short list"])
def test_invalid_answer_keeps_the_last_good_rows(e, name):
    assert lw.ingest(CFG, e, give(answer())); before = data(e)
    assert not lw.ingest(CFG, e, give(bad(BAD[name])))
    s = lw.status(e); assert data(e) == before and s["Last Attempt Status"] == "FAILED" and s["Freshness"] == "Last attempt failed" and s["Failures Since Success"] == 1

@needs_db
@pytest.mark.parametrize("error", [requests.ConnectionError("no route"), requests.Timeout("no answer in time")])
def test_api_down_or_silent(e, error):
    assert lw.ingest(CFG, e, give(answer())); before = data(e); calls = []
    class Session:
        def get(self, *a, **k): calls.append(k["timeout"]); raise error
    assert not lw.ingest(CFG, e, lambda u, p, h: get_json(u, p, h, Session(), lambda s: None))
    last = one(e, "SELECT * FROM instamart.weather_ingestion_log ORDER BY started_at DESC")
    assert len(calls) == 2 and last.api_attempts == 2 and type(error).__name__ in last.message and data(e) == before

@needs_db
def test_failed_transaction_leaves_nothing_behind(e, monkeypatch):
    assert lw.ingest(CFG, e, give(answer())); before = data(e); real = lw.store
    def broken(conn, *a):
        real(conn, *a); conn.execute(text("INSERT INTO instamart.weather_current (city) VALUES ('Nowhere')"))  # refused by the database
    monkeypatch.setattr(lw, "store", broken)
    assert not lw.ingest(CFG, e, give(answer(3))); assert data(e) == before and lw.status(e)["Last Attempt Status"] == "FAILED"

@needs_db
def test_interrupted_ingestion_leaves_nothing_behind(e, monkeypatch):
    assert lw.ingest(CFG, e, give(answer())); before = data(e); real = lw.store
    def cut(conn, *a):
        real(conn, *a); pid = conn.execute(text("SELECT pg_backend_pid()")).scalar()
        with create_engine(URL).connect() as other: other.execute(text("SELECT pg_terminate_backend(:p)"), {"p": pid})
        conn.execute(text("SELECT 1"))
    monkeypatch.setattr(lw, "store", cut)
    assert not lw.ingest(CFG, e, give(answer(3))); assert data(e) == before
    monkeypatch.setattr(lw, "store", real); assert lw.ingest(CFG, e, give(answer(3))) and lw.status(e)["Freshness"] == "Fresh"  # the next run recovers

@needs_db
def test_stale_rows_are_called_stale(e):
    assert lw.status(e)["Freshness"] == "No data"
    assert lw.ingest(CFG, e, give(answer()))
    with e.begin() as c: c.execute(text("UPDATE instamart.weather_current SET ingested_at = now() - interval '2 hours'"))
    s = lw.status(e); assert s["Freshness"] == "Stale" and 119 < s["Age Minutes"] < 121

@needs_db
def test_older_model_time_does_not_replace_newer(e):
    assert lw.ingest(CFG, e, give(answer(0, 5))) and lw.ingest(CFG, e, give(answer(5, 120)))
    assert one(e, "SELECT max(temperature_c) AS t FROM instamart.weather_current").t == 20

def test_database_down_is_logged_and_not_called_a_success(tmp_path, monkeypatch, caplog):
    down = create_engine("postgresql+psycopg2://x:x@127.0.0.1:9/x", connect_args={"connect_timeout": 2})
    monkeypatch.setattr(lw.log, "propagate", True)
    assert not lw.ingest(CFG, down, give(answer()))
    assert "FAILED" in caplog.text and "database log could not be written" in caplog.text

def test_second_run_is_refused(tmp_path, monkeypatch):
    from Automation.safe_io import Lock
    monkeypatch.setattr(config, "LOGS", tmp_path)
    monkeypatch.setattr(lw, "ingest", lambda *a: pytest.fail("a second run started"))
    with Lock(tmp_path / "live_weather.lock"): assert lw.main(["--no-sqlite"]) == 2

def test_no_password_means_a_clear_failure(tmp_path, monkeypatch, caplog):
    monkeypatch.setattr(config, "LOGS", tmp_path); monkeypatch.setattr(lw.secrets_store, "load", lambda u: None)
    assert lw.main(["--no-sqlite"]) == 1 and "9_setup_postgresql.bat" in (tmp_path / "live_weather.log").read_text()

def test_live_task_definition():
    from pathlib import Path
    from Automation.schedule import task_xml
    x = task_xml(Path("C:/Instamart-360"), "PC\\user", dt.datetime(2026, 1, 1), 15)
    assert "PT15M" in x and "Automation.live_weather" in x and "IgnoreNew" in x and "LeastPrivilege" in x and "PBIDesktop" not in x and "Password" not in x
