"""Runs the pipeline: extract, load, validate, publish.

    python -m Automation.run_pipeline                 full run
    python -m Automation.run_pipeline --skip-api      no network steps (recorded as SKIPPED)
    python -m Automation.run_pipeline --weather-only  weather API, quality checks and publishing (the hourly task)

Only one run can be active. A second start ends at once with exit code 2.
"""
from __future__ import annotations

import argparse
import logging
import platform
import sys
import time
import uuid

import pandas as pd

from Automation import config, db
from Automation.safe_io import Lock, RunActive, replace_csv
from Extraction import reports, weather
from Transformation import quality, transform

log = logging.getLogger("i360")
PUBLISH = {
    "dim_company": "SELECT * FROM dim_company ORDER BY sort_order", "dim_quarter": "SELECT * FROM dim_quarter ORDER BY quarter_index",
    "dim_metric": "SELECT * FROM dim_metric ORDER BY metric_key", "dim_source": "SELECT * FROM dim_source ORDER BY source_id", "dim_city": "SELECT * FROM dim_city ORDER BY city",
    "fact_company_quarterly": "SELECT company_key, quarter_key, metric_key, value, classification, source_ids, note FROM fact_company_quarterly ORDER BY company_key, quarter_key, metric_key",
    "fact_cost_benchmark": "SELECT * FROM fact_cost_benchmark ORDER BY benchmark_id",
    "fact_metric_audit": "SELECT * FROM fact_metric_audit ORDER BY company_key, quarter_key, metric_key",
    "fact_weather_hourly": "SELECT * FROM fact_weather_hourly ORDER BY city, observed_at", "fact_holiday": "SELECT * FROM fact_holiday ORDER BY holiday_date",
    "etl_run": "SELECT * FROM vw_run_history ORDER BY started_at", "etl_step": "SELECT * FROM etl_step ORDER BY run_id, step_no", "dq_result": "SELECT * FROM dq_result ORDER BY run_id, check_id",
}


class Run:
    def __init__(self, engine, kind):
        self.engine, self.kind, self.id = engine, kind, time.strftime("%Y%m%dT%H%M%SZ", time.gmtime()) + "-" + uuid.uuid4().hex[:4]
        self.t0, self.started, self.steps, self.no = time.time(), transform.now_utc(), [], 0
        self._row("RUNNING", None)

    def _row(self, status, message):
        done = status != "RUNNING"
        rows = sum(s["rows_written"] or 0 for s in self.steps)
        db.upsert(self.engine, "etl_run", pd.DataFrame([{"run_id": self.id, "started_at": self.started, "finished_at": transform.now_utc() if done else None,
            "duration_seconds": round(time.time() - self.t0, 2) if done else None, "status": status, "host": f"{platform.system()} {platform.machine()}",
            "database_kind": self.kind, "rows_written": rows, "message": message}]))

    def step(self, name, fn, required=True, skip=None):
        self.no += 1
        t, started, rows, attempts, status, message = time.time(), transform.now_utc(), 0, 1, "SUCCESS", None
        result = None
        if skip:
            status, message, attempts = "SKIPPED", skip, 0
        else:
            try:
                result = fn()
                rows, attempts = result if isinstance(result, tuple) else (result or 0, 1)
            except Exception as exc:  # recorded, then raised only when the step is required
                status, message = "FAILED", f"{type(exc).__name__}: {str(exc)[:300]}"
        s = {"run_id": self.id, "step_no": self.no, "step": name, "status": status, "started_at": started, "duration_seconds": round(time.time() - t, 2), "rows_written": rows, "attempts": attempts, "message": message}
        self.steps.append(s)
        db.upsert(self.engine, "etl_step", pd.DataFrame([s]))
        (log.error if status == "FAILED" else log.info)("%-28s %-8s rows=%s %s", name, status, rows, message or "")
        if status == "FAILED" and required:
            self._row("FAILED", f"{name}: {message}")
            raise SystemExit(1)

    def finish(self):
        failed = [s["step"] for s in self.steps if s["status"] == "FAILED"]
        self._row("PARTIAL" if failed else "SUCCESS", "; ".join(failed) or None)


def publish(engine) -> int:
    config.PROCESSED.mkdir(parents=True, exist_ok=True)
    n = 0
    for name, sql in PUBLISH.items():
        frame = db.query(engine, sql)
        replace_csv(frame, config.PROCESSED / f"{name}.csv")  # Power BI never sees a half-written file
        n += len(frame)
    return n


def check_letter(engine, cfg) -> int:
    """Source change detection: downloads the latest known letter and compares its KPI table with the database."""
    n = 0
    for sid, url in cfg["report_watch"]["known_letters"].items():
        pdf, digest = reports.fetch_letter(url)
        found = reports.extract(pdf)
        stored = db.query(engine, "SELECT m.metric, f.value, q.quarter_index FROM fact_company_quarterly f JOIN dim_metric m ON m.metric_key=f.metric_key JOIN dim_quarter q ON q.quarter_key=f.quarter_key WHERE f.company_key=1 ORDER BY q.quarter_index")
        for metric, values in found.items():
            last5 = stored[stored.metric == metric].value.tail(5).tolist()
            if any(abs(a - b) > 0.6 for a, b in zip(values, last5)):
                raise ValueError(f"{sid} {metric}: letter {values} differs from database {last5}")
            n += len(values)
        log.info("letter %s sha256 %s", sid, digest[:16])
    return n


def main(argv=None) -> int:
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    g = p.add_mutually_exclusive_group()
    g.add_argument("--skip-api", action="store_true", help="skip every step that needs the internet")
    g.add_argument("--weather-only", action="store_true", help="collect weather, check the data and publish")
    a = p.parse_args(argv)
    config.LOGS.mkdir(parents=True, exist_ok=True)
    handlers = [logging.FileHandler(config.LOGS / f"pipeline_{time.strftime('%Y%m')}.log", encoding="utf-8")]
    if sys.stdout is not None:  # pythonw.exe has no console
        handlers.append(logging.StreamHandler(sys.stdout))
    logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s", handlers=handlers)
    try:
        with Lock(config.LOGS / "pipeline.lock"):
            return execute(a)
    except RunActive as exc:
        log.warning("start refused: %s", exc)
        return 2
    except SystemExit:
        raise
    except Exception:
        log.exception("run stopped by an unexpected error")
        return 1


def execute(a) -> int:
    cfg = config.load()
    url = config.database_url(cfg)
    if url.startswith("sqlite"):
        (config.ROOT / cfg["sqlite_file"]).parent.mkdir(parents=True, exist_ok=True)
    engine = db.connect(url)
    db.run_script(engine, config.SQL / "tables" / "001_create_tables.sql")
    run = Run(engine, engine.dialect.name)
    state: dict = {}

    def read():
        state["raw"] = transform.read_raw(); return sum(map(len, state["raw"].values()))

    def dims():
        state["dims"] = transform.dimensions(state["raw"]); return sum(db.upsert(engine, k, v) for k, v in state["dims"].items())

    def facts():
        state["fact"] = transform.facts(state["raw"], state["dims"], run.started)
        config.CLEANED.mkdir(parents=True, exist_ok=True)
        state["fact"].to_csv(config.CLEANED / "company_quarterly_clean.csv", index=False)
        return db.upsert(engine, "fact_company_quarterly", state["fact"]) + db.upsert(engine, "fact_cost_benchmark", transform.costs(state["raw"])) + db.upsert(engine, "fact_holiday", state["raw"]["holidays"])

    def audit():
        return db.upsert(engine, "fact_metric_audit", transform.audit(state["raw"], state["dims"], state["fact"], run.started[:10]))

    def wx():
        frame, attempts = weather.fetch(cfg, state["raw"]["cities"]); return db.upsert(engine, "fact_weather_hourly", frame), attempts

    skip = "--skip-api" if a.skip_api else None
    if a.weather_only:
        if db.query(engine, "SELECT COUNT(*) AS n FROM fact_company_quarterly").n.iloc[0] == 0:
            raise RuntimeError("the database is empty, run the full pipeline once first")
        state["raw"] = {"cities": pd.read_csv(config.SOURCES / "city_indicators.csv", encoding="utf-8-sig")}
        run.step("Fetch weather API", wx, required=False)
        run.step("Data quality checks", lambda: db.upsert(engine, "dq_result", quality.run_checks(engine, run.id)))
        run.step("Publish model files", lambda: publish(engine))
        run.finish()
        publish(engine)
        return 0
    run.step("Read source files", read)
    run.step("Load dimensions", dims)
    run.step("Load facts", facts)
    run.step("Audit against filings", audit)
    run.step("Build SQL views", lambda: db.run_script(engine, config.SQL / "views" / "010_mart_views.sql"))
    run.step("Fetch weather API", wx, required=False, skip=skip)
    run.step("Check latest letter", lambda: check_letter(engine, cfg), required=False, skip=skip)
    run.step("Data quality checks", lambda: db.upsert(engine, "dq_result", quality.run_checks(engine, run.id)))
    run.step("Publish model files", lambda: publish(engine))
    run.finish()
    publish(engine)  # second write so the published log includes this run's final status
    log.info("audit: %s", db.query(engine, "SELECT status, COUNT(*) AS n FROM fact_metric_audit GROUP BY status").set_index("status").n.to_dict())
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
