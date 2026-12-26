"""Sanitized JSONL logging for the Demo Shop lab application."""

from __future__ import annotations

from datetime import datetime, timezone
import json
import logging
import os
from pathlib import Path
import sys
import uuid


PACKAGE_DIR = Path(__file__).resolve().parent
DEFAULT_LOG_PATH = Path("/var/log/demoshop/app.log")
FALLBACK_LOG_PATH = PACKAGE_DIR / "instance" / "app.log"


def _configure_logger() -> tuple[logging.Logger, Path]:
    requested = Path(os.environ.get("DEMOSHOP_LOG_PATH", str(DEFAULT_LOG_PATH)))
    try:
        requested.parent.mkdir(parents=True, exist_ok=True)
        handler = logging.FileHandler(requested, encoding="utf-8")
        log_path = requested
    except (PermissionError, OSError):
        FALLBACK_LOG_PATH.parent.mkdir(parents=True, exist_ok=True)
        handler = logging.FileHandler(FALLBACK_LOG_PATH, encoding="utf-8")
        log_path = FALLBACK_LOG_PATH
        print(
            f"Cannot write {requested}; using {FALLBACK_LOG_PATH}. "
            "Set DEMOSHOP_LOG_PATH after preparing the shared log directory.",
            file=sys.stderr,
        )

    handler.setFormatter(logging.Formatter("%(message)s"))
    logger = logging.getLogger("demo-shop-events")
    logger.setLevel(logging.INFO)
    logger.propagate = False
    logger.addHandler(handler)
    return logger, log_path


EVENT_LOGGER, LOG_PATH = _configure_logger()


def new_event_id() -> str:
    return f"IRIC-DEMO-{uuid.uuid4().hex[:12].upper()}"


def utc_timestamp() -> str:
    return datetime.now(timezone.utc).isoformat(timespec="seconds").replace("+00:00", "Z")


def client_address(request) -> str:
    """Use the direct peer address; do not trust spoofable forwarding headers."""
    return request.remote_addr or "unknown"


def write_event(*, request, event: str, outcome: str, status_code: int) -> str:
    """Write one sanitized JSON object and return its event ID."""
    event_id = new_event_id()
    record = {
        "timestamp": utc_timestamp(),
        "application": "demo-shop",
        "event_id": event_id,
        "event": event,
        "source_ip": client_address(request),
        "method": request.method,
        "path": request.path,
        "outcome": outcome,
        "status_code": status_code,
        "test": True,
    }
    EVENT_LOGGER.info(json.dumps(record, ensure_ascii=False, sort_keys=True))
    return event_id
