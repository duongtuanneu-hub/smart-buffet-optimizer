"""Settings of the web application, read from environment variables."""

from __future__ import annotations

import os
from collections.abc import Mapping
from dataclasses import dataclass
from pathlib import Path

from smart_buffet.domain.errors import ValidationError

# Not a setting on purpose: there is no login yet, so only this computer may connect (D-56).
HOST = "127.0.0.1"
LOG_LEVELS = ("DEBUG", "INFO", "WARNING", "ERROR", "CRITICAL")


@dataclass(frozen=True, slots=True)
class Settings:
    database: Path
    port: int = 8000
    seed_demo: bool = True
    log_level: str = "INFO"

    @classmethod
    def from_env(cls, env: Mapping[str, str] | None = None) -> Settings:
        env = os.environ if env is None else env
        port = env.get("SMART_BUFFET_PORT", "8000")
        if not (port.isascii() and port.isdigit() and 1024 <= int(port) <= 65535):
            raise ValidationError("SMART_BUFFET_PORT", "must be from 1024 to 65535")
        seed = env.get("SMART_BUFFET_SEED_DEMO", "true").lower()
        if seed not in ("true", "false"):
            raise ValidationError("SMART_BUFFET_SEED_DEMO", "must be true or false")
        level = env.get("SMART_BUFFET_LOG_LEVEL", "INFO").upper()
        # NOTSET is left out: the web server would then trace whole requests, addresses included.
        if level not in LOG_LEVELS:
            raise ValidationError(
                "SMART_BUFFET_LOG_LEVEL", f"must be one of {', '.join(LOG_LEVELS)}"
            )
        database = env.get("SMART_BUFFET_DB")
        return cls(
            database=Path(database).expanduser() if database else default_database(),
            port=int(port),
            seed_demo=seed == "true",
            log_level=level,
        )


def default_database() -> Path:
    """Outside the repository, so that data can neither be committed nor lost with a clone."""
    return Path.home() / ".smart-buffet" / "smart_buffet.sqlite3"
