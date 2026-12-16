"""Ticketing back end.

``TicketingBackend`` is the seam a municipality implements to connect its real
case-management system. ``LocalTicketing`` is the mock used by the demo, the
tests and pilots in read-only mode.
"""

from __future__ import annotations

import json
import threading
from dataclasses import asdict, dataclass
from datetime import datetime, timezone
from pathlib import Path
from typing import Protocol

from .procedures import Procedure

PENDING_REVIEW = "pendiente de revisión humana"


@dataclass
class Ticket:
    id: str
    procedure_id: str
    procedure_name: str
    department: str
    status: str
    created_at: str
    data: dict[str, str]


class TicketingBackend(Protocol):
    def create(self, procedure: Procedure, data: dict[str, str]) -> Ticket: ...

    def get(self, ticket_id: str) -> Ticket | None: ...


class LocalTicketing:
    """In-memory tickets, optionally persisted to a JSON file.

    Every ticket starts as "pendiente de revisión humana": nothing the agent
    files enters a department's queue until a public servant accepts it.
    """

    def __init__(self, prefix: str, path: Path | None = None):
        self.prefix = prefix
        self.path = path
        self._lock = threading.Lock()
        self._tickets: dict[str, Ticket] = {}
        if path and path.exists():
            for raw in json.loads(path.read_text(encoding="utf-8")):
                self._tickets[raw["id"]] = Ticket(**raw)

    def create(self, procedure: Procedure, data: dict[str, str]) -> Ticket:
        with self._lock:
            now = datetime.now(timezone.utc)
            ticket = Ticket(
                id=f"{self.prefix}-{now.year}-{len(self._tickets) + 1:06d}",
                procedure_id=procedure.id,
                procedure_name=procedure.name,
                department=procedure.department,
                status=PENDING_REVIEW,
                created_at=now.isoformat(timespec="seconds"),
                data=dict(data),
            )
            self._tickets[ticket.id] = ticket
            if self.path:
                self.path.parent.mkdir(parents=True, exist_ok=True)
                self.path.write_text(
                    json.dumps([asdict(t) for t in self._tickets.values()], ensure_ascii=False, indent=2),
                    encoding="utf-8",
                )
            return ticket

    def get(self, ticket_id: str) -> Ticket | None:
        return self._tickets.get(ticket_id.upper())
