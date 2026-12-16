"""Append-only, hash-chained audit log.

Every event carries the SHA-256 of the previous event, so removing or editing
a line breaks the chain and ``verify`` reports where. This gives tamper
*evidence* to an auditor holding the file; it does not stop someone with write
access from rebuilding the whole chain, so production deployments should also
ship the log to storage the application cannot rewrite.
"""

from __future__ import annotations

import hashlib
import json
import threading
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

GENESIS = "0" * 64


def _digest(event: dict[str, Any]) -> str:
    payload = json.dumps(event, sort_keys=True, ensure_ascii=False, separators=(",", ":"))
    return hashlib.sha256(payload.encode("utf-8")).hexdigest()


class AuditLog:
    """Keeps events in memory and, if a path is given, appends them as JSON lines."""

    def __init__(self, path: Path | None = None):
        self.path = path
        self.events: list[dict[str, Any]] = []
        self._lock = threading.Lock()
        if path and path.exists():
            self.events = read_events(path)
            ok, problem = verify(self.events)
            if not ok:
                raise ValueError(f"Refusing to append to a broken audit log: {problem}")

    def record(self, session: str, kind: str, /, **data: Any) -> dict[str, Any]:
        with self._lock:
            event = {
                "seq": len(self.events) + 1,
                "ts": datetime.now(timezone.utc).isoformat(timespec="seconds"),
                "session": session,
                "kind": kind,
                "data": data,
                "prev": self.events[-1]["hash"] if self.events else GENESIS,
            }
            event["hash"] = _digest(event)
            self.events.append(event)
            if self.path:
                self.path.parent.mkdir(parents=True, exist_ok=True)
                with self.path.open("a", encoding="utf-8") as handle:
                    handle.write(json.dumps(event, ensure_ascii=False) + "\n")
            return event


def read_events(path: Path) -> list[dict[str, Any]]:
    with path.open(encoding="utf-8") as handle:
        return [json.loads(line) for line in handle if line.strip()]


def verify(events: list[dict[str, Any]]) -> tuple[bool, str]:
    """Check sequence numbers, links and hashes. Returns (ok, description of the first problem)."""
    previous = GENESIS
    for position, event in enumerate(events, start=1):
        body = {k: v for k, v in event.items() if k != "hash"}
        if event.get("seq") != position:
            return False, f"event {position}: expected seq {position}, found {event.get('seq')}"
        if event.get("prev") != previous:
            return False, f"event {position}: does not link to the previous event"
        if event.get("hash") != _digest(body):
            return False, f"event {position}: content does not match its hash"
        previous = event["hash"]
    return True, ""
