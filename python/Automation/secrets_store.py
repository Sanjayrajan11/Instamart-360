"""Keeps the two database passwords in Windows Credential Manager. Nothing is written to a project file."""
from __future__ import annotations

import os

SERVICE = "Instamart360 PostgreSQL"


def save(user: str, password: str) -> None:
    import keyring
    keyring.set_password(SERVICE, user, password)


def load(user: str) -> str | None:
    """The environment variable is for tests and for computers without a credential store."""
    if os.environ.get("I360_PG_PASSWORD"):
        return os.environ["I360_PG_PASSWORD"]
    import keyring
    return keyring.get_password(SERVICE, user)
