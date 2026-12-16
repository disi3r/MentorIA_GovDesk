import json
import threading
import urllib.error
import urllib.request

import pytest

from govdesk.cli import main
from govdesk.server import serve


@pytest.fixture
def base_url(agent):
    server = serve(agent, port=0)
    threading.Thread(target=server.serve_forever, daemon=True).start()
    yield f"http://127.0.0.1:{server.server_address[1]}"
    server.shutdown()
    server.server_close()


def post(base_url, payload, raw=None):
    request = urllib.request.Request(
        f"{base_url}/api/chat",
        data=raw if raw is not None else json.dumps(payload).encode(),
        headers={"Content-Type": "application/json"},
    )
    try:
        with urllib.request.urlopen(request, timeout=5) as response:
            return response.status, json.load(response)
    except urllib.error.HTTPError as error:
        return error.code, json.load(error)


def test_chat_roundtrip_keeps_session(base_url):
    status, first = post(base_url, {"message": "Quiero reportar un bache"})
    assert status == 200 and first["state"] == "collecting"
    _, second = post(base_url, {"message": "2", "session_id": first["session_id"]})
    assert second["state"] == "collecting" and "dirección" in second["text"]


def test_bad_requests_are_rejected(base_url):
    assert post(base_url, None, raw=b"not json")[0] == 400
    assert post(base_url, {"mensaje": "hola"})[0] == 400
    assert post(base_url, {"message": "hola", "session_id": "../../etc"})[0] == 400
    assert post(base_url, {"message": "x" * 3000})[0] == 400
    assert post(base_url, None, raw=b"x" * 20000)[0] == 413


def test_index_and_health(base_url):
    with urllib.request.urlopen(f"{base_url}/api/health", timeout=5) as response:
        assert json.load(response)["status"] == "ok"
    with urllib.request.urlopen(base_url, timeout=5) as response:
        assert b"MentorIA GovDesk" in response.read()


def test_cli_ask_stats_and_audit_verify(tmp_path, capsys, monkeypatch):
    monkeypatch.delenv("GOVDESK_PROVIDER", raising=False)
    log = tmp_path / "audit.jsonl"
    assert main(["--audit-log", str(log), "ask", "¿Cuánto cuesta registrar un negocio?", "--json"]) == 0
    assert json.loads(capsys.readouterr().out)["citations"][0]["citation"] == "ORD-02-2024, Art. 3"

    assert main(["stats", str(log)]) == 0
    assert "Questions answered with a citation: 1" in capsys.readouterr().out
    assert main(["audit-verify", str(log)]) == 0

    log.write_text(log.read_text(encoding="utf-8").replace("negocio", "NEGOCIO", 1), encoding="utf-8")
    assert main(["audit-verify", str(log)]) == 1
    assert "BROKEN" in capsys.readouterr().out
