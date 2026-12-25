"""Database access: schema creation and idempotent upserts for SQLite and PostgreSQL."""
from __future__ import annotations

from pathlib import Path
from typing import Iterable

import pandas as pd
from sqlalchemy import create_engine, event, text
from sqlalchemy.engine import Engine

KEYS = {
    "dim_company": ["company_key"],
    "dim_quarter": ["quarter_key"],
    "dim_metric": ["metric_key"],
    "dim_source": ["source_id"],
    "dim_city": ["city"],
    "fact_company_quarterly": ["company_key", "quarter_key", "metric_key"],
    "fact_cost_benchmark": ["benchmark_id"],
    "fact_metric_audit": ["company_key", "quarter_key", "metric_key"],
    "fact_weather_hourly": ["city", "observed_at"],
    "fact_holiday": ["holiday_date", "holiday"],
    "etl_run": ["run_id"],
    "etl_step": ["run_id", "step_no"],
    "dq_result": ["run_id", "check_id"],
}


def connect(url: str) -> Engine:
    engine = create_engine(url, future=True)
    if url.startswith("sqlite"):
        @event.listens_for(engine, "connect")
        def _pragma(conn, _record):  # keeps SQLite safe on synced or mounted folders
            conn.execute("PRAGMA foreign_keys=ON")
            conn.execute("PRAGMA journal_mode=MEMORY")
    return engine


def run_script(engine: Engine, path: Path) -> None:
    sql = "\n".join(l for l in path.read_text(encoding="utf-8").splitlines() if not l.strip().startswith("--"))
    with engine.begin() as conn:
        for statement in (s.strip() for s in sql.split(";")):
            if statement:
                conn.execute(text(statement))


def upsert(engine: Engine, table: str, frame: pd.DataFrame) -> int:
    """Insert or update by primary key, so a repeated run never adds a duplicate row."""
    if frame.empty:
        return 0
    keys, cols = KEYS[table], list(frame.columns)
    updates = [c for c in cols if c not in keys]
    action = "DO UPDATE SET " + ", ".join(f"{c}=excluded.{c}" for c in updates) if updates else "DO NOTHING"
    sql = text(
        f"INSERT INTO {table} ({', '.join(cols)}) VALUES ({', '.join(':' + c for c in cols)}) "
        f"ON CONFLICT ({', '.join(keys)}) {action}"
    )
    rows = frame.astype(object).where(frame.notna(), None).to_dict("records")
    with engine.begin() as conn:
        conn.execute(sql, rows)
    return len(rows)


def query(engine: Engine, sql: str, **params) -> pd.DataFrame:
    with engine.connect() as conn:
        return pd.read_sql_query(text(sql), conn, params=params)


def tables(engine: Engine, names: Iterable[str]) -> dict[str, int]:
    return {n: int(query(engine, f"SELECT COUNT(*) AS n FROM {n}")["n"].iloc[0]) for n in names}
