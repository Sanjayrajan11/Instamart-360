"""One-time setup of the live weather database on a PostgreSQL server that already runs on this computer.

    python -m Automation.setup_postgres [--host localhost] [--port 5432] [--admin postgres] [--no-self-test]

You type two passwords in this window. They are not shown.
  1. The password of the PostgreSQL administrator. It is used once and never saved.
  2. A new password that you choose for the read-only report login. You type it again in Power BI.
A random password is made for the ingestion login. Both login passwords are kept in Windows Credential Manager.

It creates only the database instamart_360, the schema instamart and two logins. Other databases are not touched.
The SQLite history is copied and compared. The SQLite file stays as it is.
"""
from __future__ import annotations

import argparse
import getpass
import os
import secrets
import subprocess
import sys

import psycopg2
from psycopg2 import sql
from psycopg2.extensions import encrypt_password
from sqlalchemy import create_engine, text
from sqlalchemy.engine import URL

from Automation import config, db, live_weather, secrets_store


def role(cur, conn, name: str, password: str) -> None:
    """Creates a login or gives this project's own login a new password. The server only receives the scrambled form."""
    cur.execute("SELECT 1 FROM pg_roles WHERE rolname = %s", (name,))
    verb = "ALTER" if cur.fetchone() else "CREATE"
    scrambled = encrypt_password(password, name, conn, "scram-sha-256")
    cur.execute(sql.SQL(verb + " ROLE {} LOGIN NOSUPERUSER NOCREATEDB NOCREATEROLE NOREPLICATION CONNECTION LIMIT 20 PASSWORD {}").format(sql.Identifier(name), sql.Literal(scrambled)))


def grants(cur, p: dict) -> None:
    d, w, r = sql.Identifier(p["database"]), sql.Identifier(p["ingest_user"]), sql.Identifier(p["report_user"])
    for q in ("REVOKE ALL ON DATABASE {d} FROM PUBLIC", "GRANT CONNECT ON DATABASE {d} TO {w}, {r}", "GRANT USAGE ON SCHEMA instamart TO {w}, {r}",
              "GRANT SELECT, INSERT, UPDATE ON instamart.weather_city, instamart.weather_current, instamart.weather_history, instamart.weather_forecast TO {w}",
              "GRANT DELETE ON instamart.weather_forecast TO {w}", "GRANT SELECT, INSERT ON instamart.weather_ingestion_log TO {w}", "GRANT SELECT ON instamart.vw_pipeline_status TO {w}",
              "GRANT SELECT ON instamart.vw_live_current, instamart.vw_live_hourly, instamart.vw_pipeline_status TO {r}",
              "ALTER ROLE {r} IN DATABASE {d} SET default_transaction_read_only = on", "ALTER ROLE {r} IN DATABASE {d} SET statement_timeout = '30s'"):
        cur.execute(sql.SQL(q).format(d=d, w=w, r=r))


def migrate(target, source) -> tuple[int, int, int]:
    """Copies the SQLite hours that PostgreSQL does not hold yet. Returns SQLite rows, rows found again, rows with another value."""
    old = db.query(source, "SELECT city, observed_at, temperature_c, precipitation_mm, wind_kmh, weather_code, fetched_at FROM fact_weather_hourly")
    rows = [{**{k: (None if v != v else v) for k, v in r.items()}, "observed_at": r["observed_at"] + "+05:30"} for r in old.to_dict("records")]
    places = live_weather.cities()
    with target.begin() as c:
        c.execute(text("INSERT INTO instamart.weather_city (city, latitude, longitude) VALUES (:city, :latitude, :longitude) ON CONFLICT (city) DO NOTHING"), places.to_dict("records"))
        c.execute(text("""INSERT INTO instamart.weather_history (city, hour_at, temperature_c, rain_mm, wind_kmh, weather_code, origin, first_ingested_at)
            VALUES (:city, CAST(:observed_at AS timestamptz), :temperature_c, :precipitation_mm, :wind_kmh, :weather_code, 'SQLite', CAST(:fetched_at AS timestamptz)) ON CONFLICT (city, hour_at) DO NOTHING"""), rows)
    with target.connect() as c:
        new = {(r.city, r.hour_ist): (r.temperature_c, r.rain_mm, r.wind_kmh) for r in c.execute(text("SELECT city, to_char(hour_at AT TIME ZONE 'Asia/Kolkata', 'YYYY-MM-DD\"T\"HH24:MI') AS hour_ist, temperature_c, rain_mm, wind_kmh FROM instamart.weather_history"))}
    keys = [(r["city"], r["observed_at"][:16]) for r in rows]
    differ = sum(1 for k, r in zip(keys, rows) if k in new and new[k] != (r["temperature_c"], r["precipitation_mm"], r["wind_kmh"]))
    return len(rows), sum(k in new for k in keys), differ


def self_test(admin_url, host: str, port: int) -> bool:
    """Runs the failure tests against a temporary database, so the real one is not involved."""
    name = "instamart_360_selftest_" + secrets.token_hex(3)
    admin = create_engine(admin_url("postgres"), isolation_level="AUTOCOMMIT")
    with admin.connect() as c: c.execute(text(f'CREATE DATABASE "{name}"'))
    config.LOGS.mkdir(parents=True, exist_ok=True)
    try:
        env = {**os.environ, "I360_TEST_PG": admin_url(name).render_as_string(hide_password=False)}
        r = subprocess.run([sys.executable, "-m", "pytest", "../tests/test_live_weather.py", "-q", "-p", "no:cacheprovider", "--basetemp", str(config.LOGS / "test_tmp_live")], env=env, capture_output=True, text=True, timeout=300)
        out = r.stdout.strip().splitlines()
        (config.LOGS / "live_failure_tests.txt").write_text("\n".join(l for l in out if "://" not in l), encoding="utf-8")
        print("  " + (out[-1] if out else "no output"))
        return r.returncode == 0
    finally:
        with admin.connect() as c: c.execute(text(f'DROP DATABASE IF EXISTS "{name}" WITH (FORCE)'))
        admin.dispose()


def main(argv=None) -> int:
    a = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    cfg = config.load(); p = cfg["postgres"]
    a.add_argument("--host", default=p["host"]); a.add_argument("--port", type=int, default=p["port"]); a.add_argument("--admin", default="postgres"); a.add_argument("--no-self-test", action="store_true")
    a = a.parse_args(argv)
    print("Instamart 360: live weather database\n")
    conn = None
    for left in (2, 1, 0):
        pw = os.environ.get("I360_PG_ADMIN_PASSWORD") or getpass.getpass(f"1. Password of the PostgreSQL user '{a.admin}' (not shown): ")
        try:
            conn = psycopg2.connect(host=a.host, port=a.port, user=a.admin, password=pw, dbname="postgres", connect_timeout=10); break
        except psycopg2.OperationalError as exc:
            print("   Could not connect:", (str(exc).strip().splitlines() or ["no reason given"])[-1][:200])
            if not left or os.environ.get("I360_PG_ADMIN_PASSWORD"): return 1
    conn.autocommit = True
    cur = conn.cursor(); cur.execute("SHOW server_version"); print("   Connected to PostgreSQL", cur.fetchone()[0].split()[0])
    try:  # after a password reset the server may still accept anyone
        psycopg2.connect(host=a.host, port=a.port, user=a.admin, password="wrong-" + secrets.token_hex(6), dbname="postgres", connect_timeout=10).close()
        print("\n   STOP: this server accepts ANY password, so your password is not protecting it.\n   In pg_hba.conf put scram-sha-256 back in place of trust, restart the PostgreSQL service, then run this file again.")
        (config.LOGS / "setup_postgres.txt").write_text("server accepts any password", encoding="utf-8")
        return 1
    except psycopg2.OperationalError:
        print("   Checked: a wrong password is refused")
    reader = os.environ.get("I360_PG_REPORT_PASSWORD")
    while not reader:
        print(f"\n2. Choose a NEW password for the read-only login '{p['report_user']}'. You will type it once in Power BI.")
        x = getpass.getpass("   New password, 8 characters or more (not shown): ")
        if len(x) < 8 or x == pw: print("   Use 8 characters or more, and not the administrator password."); continue
        if getpass.getpass("   Same password again: ") == x: reader = x
        else: print("   The two did not match.")
    writer = secrets.token_urlsafe(32)
    cur.execute("SELECT 1 FROM pg_database WHERE datname = %s", (p["database"],))
    if not cur.fetchone(): cur.execute(sql.SQL("CREATE DATABASE {} ENCODING 'UTF8' TEMPLATE template0").format(sql.Identifier(p["database"]))); print(f"\nCreated database {p['database']}")
    else: print(f"\nDatabase {p['database']} is there already and is kept")
    role(cur, conn, p["ingest_user"], writer); role(cur, conn, p["report_user"], reader)
    url = lambda name: URL.create("postgresql+psycopg2", a.admin, pw, a.host, a.port, name)
    own = create_engine(url(p["database"]))
    for f in ("100_weather_schema.sql", "110_report_views.sql"): db.run_script(own, config.SQL / "postgresql" / f)
    raw = psycopg2.connect(host=a.host, port=a.port, user=a.admin, password=pw, dbname=p["database"])
    with raw, raw.cursor() as c: grants(c, p)
    raw.close(); print("Schema, views and the two logins are ready")
    secrets_store.save(p["ingest_user"], writer); secrets_store.save(p["report_user"], reader); print("Login passwords are in Windows Credential Manager")
    source = db.connect(f"sqlite:///{(config.ROOT / cfg['sqlite_file']).as_posix()}")
    n, found, differ = migrate(own, source)
    print(f"History: {n} hours in SQLite, {found} of them in PostgreSQL, {differ} with a newer value")
    code = 0 if n == found else 1
    if not a.no_self_test:
        print("Failure tests in a temporary database:"); code |= 0 if self_test(url, a.host, a.port) else 1
    own.dispose(); conn.close(); pw = None
    print("\nFirst real ingestion:")
    code |= live_weather.main(["--no-sqlite"])
    print("\nSETUP COMPLETE" if code == 0 else "\nSETUP FINISHED WITH A PROBLEM. See the lines above.")
    return code


if __name__ == "__main__":
    raise SystemExit(main())
