"""Loads the project into a PostgreSQL server that you already run, and compares it with the SQLite file.

    python -m Automation.load_postgres [--host localhost] [--port 5432] [--user postgres] [--database instamart360]

You type the password in this window. It is not shown, not written to any file and not kept after the window closes.
The database is created when it does not exist. Tables of other databases are never touched.
"""
from __future__ import annotations

import argparse
import getpass
import os
import sys

from sqlalchemy import create_engine, text
from sqlalchemy.engine import URL

from Automation import config, db


def compare(target, source) -> list[tuple[str, int, int]]:
    names = ["dim_company", "dim_quarter", "dim_metric", "dim_source", "dim_city", "fact_company_quarterly", "fact_cost_benchmark", "fact_metric_audit", "fact_holiday"]
    a, b = db.tables(target, names), db.tables(source, names)
    return [(n, a[n], b[n]) for n in names]


def main(argv=None, password=None) -> int:
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--host", default="localhost"); p.add_argument("--port", type=int, default=5432)
    p.add_argument("--user", default="postgres"); p.add_argument("--database", default="instamart360")
    p.add_argument("--skip-api", action="store_true")
    a = p.parse_args(argv)
    if not a.database.replace("_", "").isalnum():
        print("Use letters, digits and underscores in the database name."); return 1
    password = password if password is not None else getpass.getpass(f"Password for {a.user} on {a.host}:{a.port} (not shown): ")
    url = lambda name: URL.create("postgresql+psycopg2", a.user, password or None, a.host, a.port, name)
    try:
        admin = create_engine(url("postgres"), isolation_level="AUTOCOMMIT")
        with admin.connect() as c:
            if not c.execute(text("SELECT 1 FROM pg_database WHERE datname = :n"), {"n": a.database}).scalar():
                c.execute(text(f'CREATE DATABASE "{a.database}" ENCODING \'UTF8\' TEMPLATE template0')); print(f"Created database {a.database}")
    except Exception as exc:
        print("Could not connect:", str(exc).splitlines()[0][:200]); return 1
    os.environ[config.load()["database_url_env"]] = url(a.database).render_as_string(hide_password=False)  # for this process only
    from Automation import run_pipeline
    code = run_pipeline.main(["--skip-api"] if a.skip_api else [])
    if code: return code
    lite = db.connect(f"sqlite:///{(config.ROOT / config.load()['sqlite_file']).as_posix()}")
    rows = compare(db.connect(os.environ[config.load()["database_url_env"]]), lite)
    print(f"{'table':28}{'PostgreSQL':>12}{'SQLite':>10}")
    for n, x, y in rows: print(f"{n:28}{x:>12}{y:>10}  {'OK' if x == y else 'DIFFERENT'}")
    return 0 if all(x == y for _, x, y in rows) else 1


if __name__ == "__main__":
    raise SystemExit(main())
