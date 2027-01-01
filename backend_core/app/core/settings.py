"""Settings of the web application, read from environment variables."""

from __future__ import annotations

import os
import stat
from collections.abc import Mapping
from dataclasses import dataclass
from pathlib import Path

from app.shared.errors import ValidationError

# Not a setting on purpose: there is no login yet, so only this computer may connect (D-56).
HOST = "127.0.0.1"
# The operating systems allow about 104 bytes for the address of a Unix socket.
MAX_SOCKET_PATH_BYTES = 100
LOG_LEVELS = ("DEBUG", "INFO", "WARNING", "ERROR", "CRITICAL")


@dataclass(frozen=True, slots=True)
class Settings:
    database: Path
    port: int = 8000
    seed_demo: bool = True
    log_level: str = "INFO"
    # Set only when the gateway (gateway/README.md) stands in front. Then nothing listens on a port.
    gateway_socket: Path | None = None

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
            gateway_socket=_gateway_socket(env.get("SMART_BUFFET_GATEWAY_SOCKET")),
        )


def _gateway_socket(text: str | None) -> Path | None:
    """The folder is what keeps other accounts out: uvicorn lets everybody write to the socket.

    Anything doubtful is an error. Falling back to a port would open a way around the gateway.
    """
    if text is None:
        return None

    def wrong(message: str) -> ValidationError:
        return ValidationError("SMART_BUFFET_GATEWAY_SOCKET", message)

    path = Path(text)
    if not path.is_absolute() or ".." in path.parts:
        raise wrong("must be an absolute path")
    if len(os.fsencode(path)) > MAX_SOCKET_PATH_BYTES:
        raise wrong(f"must be at most {MAX_SOCKET_PATH_BYTES} bytes")
    try:
        folder = path.parent.lstat()
    except OSError:
        raise wrong("must be in a folder that exists") from None
    if not stat.S_ISDIR(folder.st_mode):
        raise wrong("must be in a real folder, not a link")
    if folder.st_uid != os.getuid() or stat.S_IMODE(folder.st_mode) != 0o700:
        raise wrong("must be in a folder of this user with mode 0700")
    if os.path.lexists(path):
        raise wrong("must not exist yet")
    return path


def default_database() -> Path:
    """Outside the repository, so that data can neither be committed nor lost with a clone."""
    return Path.home() / ".smart-buffet" / "smart_buffet.sqlite3"
