"""Central configuration. Every path in the pipeline is resolved from one root."""
from __future__ import annotations

import json
import os
from pathlib import Path

ROOT = Path(os.environ.get("I360_ROOT", Path(__file__).resolve().parents[2]))
CONFIG_FILE = ROOT / "automation" / "configuration" / "config.json"

RAW = ROOT / "data" / "raw"
SOURCES = ROOT / "data" / "sources"
CLEANED = ROOT / "data" / "cleaned"
PROCESSED = ROOT / "data" / "processed"
HISTORICAL = ROOT / "data" / "historical"
API_DATA = ROOT / "data" / "api_data"
LOGS = ROOT / "automation" / "logs"
SQL = ROOT / "sql"


def load() -> dict:
    return json.loads(CONFIG_FILE.read_text(encoding="utf-8"))


def database_url(cfg: dict) -> str:
    """PostgreSQL when the environment variable is set, SQLite on D drive otherwise.

    The connection string is never written to a file, because it can hold a password.
    """
    url = os.environ.get(cfg["database_url_env"], "").strip()
    return url or f"sqlite:///{(ROOT / cfg['sqlite_file']).as_posix()}"
