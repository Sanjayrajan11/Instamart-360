"""Automated tests. The API payloads below are test fixtures only. They never reach the project database."""
import math
import sys
from pathlib import Path

import pandas as pd
import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "python"))
from Analysis.simulator import BASE, SCENARIOS  # noqa: E402
from Automation import config, db  # noqa: E402
from Extraction import reports, weather  # noqa: E402
from Transformation import transform  # noqa: E402
from Transformation.reference import quarter  # noqa: E402


@pytest.fixture()
def engine(tmp_path):
    e = db.connect(f"sqlite:///{tmp_path / 't.db'}")
    db.run_script(e, config.SQL / "tables" / "001_create_tables.sql")
    return e


@pytest.fixture(scope="module")
def built():
    raw = transform.read_raw(); dims = transform.dimensions(raw)
    return raw, dims, transform.facts(raw, dims, "2026-12-25T00:00:00Z")


# ---- regression against the original Instamart Store Lab ----
@pytest.mark.parametrize("name,break_even,result", [("Base case", 1386, -140145), ("Combined", 940, 270192), ("Basket +50", 1072, 112848), ("Delivery -10%", 1172, 17199)])
def test_original_scenarios(name, break_even, result):
    s = SCENARIOS[name]
    assert s.break_even == break_even and round(s.result) == result

def test_break_even_is_the_first_profitable_volume():
    for s in SCENARIOS.values():
        be = s.break_even
        assert (be - 1) * 30 * s.contribution < s.fixed <= be * 30 * s.contribution

def test_zero_and_negative_contribution_have_no_break_even():
    from dataclasses import replace
    s = replace(BASE, delivery=80)
    assert s.contribution < 0 and s.break_even is None and s.payback_months() is None
    z = replace(BASE, delivery=0, supply=0, packaging=0, rate=0)
    assert z.contribution == 0 and z.break_even is None

# ---- data ----
def test_quarter_dates():
    assert quarter("Q2FY27")["quarter_end"] == "2026-09-30" and quarter("Q4FY27")["quarter_start"] == "2027-01-01" and quarter("Q1FY25")["days_in_quarter"] == 91

def test_grain_is_unique(built):
    assert not built[2].duplicated(["company_key", "quarter_key", "metric_key"]).any()

def test_no_audit_mismatch(built):
    a = transform.audit(*built, "2026-12-25")
    assert (a.status != "MISMATCH").all() and (a.status == "VERIFIED").sum() > 200

def test_audit_catches_a_wrong_number(built):
    raw, dims, fact = built
    bad = fact.copy(); i = bad[(bad.company_key == 1) & (bad.quarter_key == 202702) & (bad.metric_key == 1)].index[0]
    bad.loc[i, "value"] = 150.0
    assert (transform.audit(raw, dims, bad, "2026-12-25").status == "MISMATCH").sum() >= 1

def test_upsert_is_idempotent(engine, built):
    _, dims, fact = built
    for _ in range(3):
        for k, v in dims.items(): db.upsert(engine, k, v)
        db.upsert(engine, "fact_company_quarterly", fact)
    assert db.tables(engine, ["fact_company_quarterly"])["fact_company_quarterly"] == len(fact)

def test_unknown_metric_is_rejected(built):
    raw = {k: v.copy() for k, v in built[0].items()}; raw["facts"].loc[0, "metric"] = "mystery"
    with pytest.raises(ValueError): transform.facts(raw, built[1], "x")

# ---- failure handling ----
class Reply:
    def __init__(self, code, body=None): self.status_code, self.body = code, body
    def json(self): return self.body

class Session:
    def __init__(self, replies): self.replies, self.calls = list(replies), 0
    def get(self, *a, **k): self.calls += 1; return self.replies.pop(0)

HTTP = {"timeout_seconds": 1, "max_attempts": 3, "backoff_seconds": 0}

def test_retry_then_success():
    s = Session([Reply(503), Reply(429), Reply(200, {"ok": 1})])
    assert weather.get_json("u", {}, HTTP, s, lambda _: None) == ({"ok": 1}, 3)

def test_retries_stop_at_the_limit():
    s = Session([Reply(500)] * 9)
    with pytest.raises(RuntimeError): weather.get_json("u", {}, HTTP, s, lambda _: None)
    assert s.calls == 3

def test_client_error_is_not_retried():
    s = Session([Reply(404)] * 3)
    with pytest.raises(RuntimeError): weather.get_json("u", {}, HTTP, s, lambda _: None)
    assert s.calls == 1

def test_missing_city_in_response_is_rejected():
    with pytest.raises(ValueError): weather.parse([{"hourly": {}}], pd.DataFrame({"city": ["A", "B"]}), "t", "W1")

def test_letter_parser_reads_the_kpi_block():
    text = "Quick commerce\nTotal orders (Mn) 100.8 106.4 112.6 114.5 130.3\nAOV (INR/order) 697 746 700 691 708\nAdjusted EBITDA (INR Cr) (849) (908) (858) (778) (895)\nActive dark stores (exit) 1,102 1,136 1,143 1,171 1,240\nActive dark store area (Mn sq ft) 4.59 4.79 4.81 4.92 5.21"
    r = reports.parse_text(text)
    assert r["orders"][-1] == 130.3 and r["adj_ebitda"] == [-849, -908, -858, -778, -895] and r["dark_stores_end"][-1] == 1240 and r["store_area"][0] == 4.59

# ---- one run at a time, and safe files ----
def test_second_run_is_refused_and_a_dead_lock_is_taken_over(tmp_path):
    import os
    from Automation.safe_io import Lock, RunActive
    f = tmp_path / "x.lock"
    with Lock(f):
        with pytest.raises(RunActive):
            with Lock(f): pass
    assert not f.exists()
    f.write_text("1"); os.utime(f, (0, 0))
    with Lock(f): assert f.exists()

def test_published_file_is_swapped_in_one_move(tmp_path, monkeypatch):
    import os
    from Automation import safe_io
    f = tmp_path / "a.csv"; f.write_text("old"); real, calls = os.replace, []
    def busy(a, b):
        calls.append(1)
        if len(calls) < 3: assert f.read_text() == "old"; raise PermissionError("open in another program")
        return real(a, b)
    monkeypatch.setattr(safe_io.os, "replace", busy)
    safe_io.replace_csv(pd.DataFrame({"x": [1]}), f, sleep=lambda _: None)
    assert f.read_text().split() == ["x", "1"] and len(calls) == 3

def _isolated(tmp_path, monkeypatch, body):
    """A copy of the source files in a temporary folder, with a stub in place of the network."""
    import shutil
    from Automation import run_pipeline
    root = config.ROOT
    for d in ("data/raw", "data/sources", "sql/tables", "sql/views", "automation/configuration"): shutil.copytree(root / d, tmp_path / d)
    for name in ("RAW", "SOURCES", "CLEANED", "PROCESSED", "API_DATA", "LOGS", "SQL", "ROOT", "CONFIG_FILE"): monkeypatch.setattr(config, name, tmp_path / getattr(config, name).relative_to(root) if name != "ROOT" else tmp_path)
    monkeypatch.delenv("I360_DATABASE_URL", raising=False)
    monkeypatch.setattr(weather, "get_json", body)
    return run_pipeline

def _reply(url, params, http, session=None, sleep=None):
    hours = [f"2026-12-01T{h:02d}:00" for h in range(24)]
    return [{"hourly": {"time": hours, "temperature_2m": [20.0] * 24, "precipitation": [0.0] * 24, "wind_speed_10m": [5.0] * 24, "weather_code": [0] * 24}}] * len(params["latitude"].split(",")), 1

def test_weather_only_run_adds_no_duplicate_hours(tmp_path, monkeypatch):
    r = _isolated(tmp_path, monkeypatch, _reply)
    assert r.main(["--weather-only"]) == 1                      # an empty database is refused, not filled in part
    assert r.main(["--skip-api"]) == 0
    for _ in range(2): assert r.main(["--weather-only"]) == 0
    e = db.connect(config.database_url(config.load()))
    assert db.tables(e, ["fact_weather_hourly"])["fact_weather_hourly"] == 7 * 24
    assert len(pd.read_csv(config.PROCESSED / "fact_weather_hourly.csv")) == 7 * 24 and not list(config.PROCESSED.glob("*.tmp")) and not (config.LOGS / "pipeline.lock").exists()

def test_api_failure_is_logged_and_the_run_goes_on(tmp_path, monkeypatch):
    def down(*a, **k): raise RuntimeError("request failed after 3 attempt(s)")
    r = _isolated(tmp_path, monkeypatch, down)
    assert r.main(["--skip-api"]) == 0 and r.main(["--weather-only"]) == 0
    e = db.connect(config.database_url(config.load()))
    s = db.query(e, "SELECT status FROM etl_step WHERE step='Fetch weather API' ORDER BY started_at, run_id"); last = db.query(e, "SELECT status, message FROM etl_run ORDER BY started_at DESC, status LIMIT 2")
    assert set(s.status) == {"SKIPPED", "FAILED"} and "PARTIAL" in set(last.status)

def test_task_definition_is_safe():
    import datetime as dt
    import xml.etree.ElementTree as ET
    from Automation.schedule import task_xml
    x = task_xml(Path("C:/Instamart-360"), "PC\\user", dt.datetime(2026, 1, 1)); ET.fromstring(x.replace('encoding="UTF-16"', ""))
    assert "PT60M" in x and "LeastPrivilege" in x and "IgnoreNew" in x and "PT5M" in x and "--weather-only" in x and "Password" not in x and "PBIDesktop" not in x

def test_company_letters_replace_tracker_values(built):
    raw, dims, fact = built
    m = dims["dim_metric"].set_index("metric").metric_key
    v = lambda metric, q: fact[(fact.company_key == 2) & (fact.quarter_key == q) & (fact.metric_key == m[metric])].iloc[0]
    assert v("contribution_margin_pct", 202604).value == 5.4 and "Corrected from 4.2" in v("contribution_margin_pct", 202604).note
    assert v("order_value_nov", 202601).value == 9203 and v("orders", 202602).value == 222.7
    assert set(transform.audit(raw, dims, fact, "2026-12-25").status) == {"VERIFIED", "RECALCULATED"}
