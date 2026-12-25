"""File safety: one active run at a time, and files that are replaced in one move."""
from __future__ import annotations

import os
import time
from pathlib import Path

import pandas as pd


class RunActive(RuntimeError):
    """Another run holds the lock."""


class Lock:
    """A lock file with the process id. A lock older than max_age belongs to a run that died, and is taken over."""

    def __init__(self, path: Path, max_age: int = 900):
        self.path, self.max_age = Path(path), max_age

    def _create(self):
        fd = os.open(self.path, os.O_CREAT | os.O_EXCL | os.O_WRONLY)
        with os.fdopen(fd, "w", encoding="utf-8") as f:
            f.write(f"{os.getpid()} {time.strftime('%Y-%m-%dT%H:%M:%S')}")

    def __enter__(self):
        try:
            self._create()
        except FileExistsError:
            age = time.time() - self.path.stat().st_mtime
            if age < self.max_age:
                raise RunActive(f"another run started {age:.0f} seconds ago ({self.path.name})") from None
            os.replace(self.path, self.path.with_suffix(".stale"))
            self._create()
        return self

    def __exit__(self, *exc):
        try:
            self.path.unlink()
        except PermissionError:  # a folder without delete rights: age the lock instead
            os.utime(self.path, (0, 0))
        return False


def replace_csv(frame: pd.DataFrame, path: Path, attempts: int = 6, wait: float = 0.5, sleep=time.sleep) -> None:
    """Writes beside the target and swaps it in one move, so a reader sees the old file or the new one, never a part."""
    path = Path(path)
    temp = path.with_name(path.name + ".tmp")
    frame.to_csv(temp, index=False, encoding="utf-8")
    for n in range(1, attempts + 1):
        try:
            os.replace(temp, path)
            return
        except PermissionError:  # Windows refuses the swap while another program has the file open
            if n == attempts:
                raise
            sleep(wait * n)
