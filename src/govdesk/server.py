"""Minimal HTTP API and chat page, built on the standard library.

This server is a demonstrator for local use and pilots behind a reverse proxy.
It has no authentication, rate limiting or TLS of its own.
"""

from __future__ import annotations

import json
import re
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

from . import __version__
from .agent import GovDeskAgent

MAX_BODY = 16 * 1024
MAX_MESSAGE = 2000
_SESSION = re.compile(r"^[0-9a-f]{32}$")
_INDEX = Path(__file__).parent / "web" / "index.html"


def make_handler(agent: GovDeskAgent) -> type[BaseHTTPRequestHandler]:
    class Handler(BaseHTTPRequestHandler):
        server_version = f"GovDesk/{__version__}"

        def _send(self, status: int, body: bytes, content_type: str) -> None:
            self.send_response(status)
            self.send_header("Content-Type", content_type)
            self.send_header("Content-Length", str(len(body)))
            self.send_header("X-Content-Type-Options", "nosniff")
            self.send_header(
                "Content-Security-Policy", "default-src 'self'; style-src 'unsafe-inline'; script-src 'unsafe-inline'"
            )
            self.end_headers()
            self.wfile.write(body)

        def _json(self, status: int, payload: dict) -> None:
            self._send(
                status, json.dumps(payload, ensure_ascii=False).encode("utf-8"), "application/json; charset=utf-8"
            )

        def do_GET(self) -> None:  # noqa: N802 - http.server API
            if self.path in ("/", "/index.html"):
                self._send(200, _INDEX.read_bytes(), "text/html; charset=utf-8")
            elif self.path == "/api/health":
                self._json(200, {"status": "ok", "version": __version__, "municipality": agent.municipality["name"]})
            else:
                self._json(404, {"error": "not found"})

        def do_POST(self) -> None:  # noqa: N802 - http.server API
            if self.path != "/api/chat":
                return self._json(404, {"error": "not found"})
            try:
                length = int(self.headers.get("Content-Length", "0"))
            except ValueError:
                return self._json(400, {"error": "invalid Content-Length"})
            if not 0 < length <= MAX_BODY:
                return self._json(413, {"error": "request body missing or too large"})
            try:
                payload = json.loads(self.rfile.read(length))
                message = payload["message"]
                session_id = payload.get("session_id") or agent.new_session_id()
            except (ValueError, KeyError, TypeError, AttributeError):
                return self._json(400, {"error": 'expected JSON like {"message": "...", "session_id": "..."}'})
            if not isinstance(message, str) or len(message) > MAX_MESSAGE:
                return self._json(400, {"error": f"message must be a string of at most {MAX_MESSAGE} characters"})
            if not isinstance(session_id, str) or not _SESSION.match(session_id):
                return self._json(400, {"error": "invalid session_id"})
            reply = agent.handle(session_id, message)
            self._json(200, {"session_id": session_id, **reply.as_dict()})

        def log_message(self, format: str, *args) -> None:  # noqa: A002
            # Request lines are not logged: the audit log is the single, redacted record.
            pass

    return Handler


def serve(agent: GovDeskAgent, host: str = "127.0.0.1", port: int = 8000) -> ThreadingHTTPServer:
    return ThreadingHTTPServer((host, port), make_handler(agent))
