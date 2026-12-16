import json

import pytest

from govdesk.audit import AuditLog, read_events, verify
from govdesk.privacy import redact


def test_redact_personal_data():
    text = redact("Soy Ana, cédula 001-0000000-1, tel 809-555-0100, ana@example.org, cuenta 123456789")
    for leaked in ["001-0000000-1", "809-555-0100", "ana@example.org", "123456789"]:
        assert leaked not in text
    assert "Ana" in text


def test_chain_verifies_and_detects_tampering(tmp_path):
    path = tmp_path / "audit.jsonl"
    log = AuditLog(path)
    for i in range(4):
        log.record("s", "message", text=f"m{i}")
    events = read_events(path)
    assert verify(events) == (True, "")

    edited = json.loads(json.dumps(events))
    edited[1]["data"]["text"] = "otra cosa"
    assert verify(edited)[0] is False

    assert verify(events[:1] + events[2:])[0] is False


def test_log_resumes_and_refuses_broken_file(tmp_path):
    path = tmp_path / "audit.jsonl"
    AuditLog(path).record("s", "message", text="a")
    resumed = AuditLog(path)
    assert resumed.record("s", "message", text="b")["seq"] == 2
    assert verify(read_events(path))[0]

    lines = path.read_text(encoding="utf-8").splitlines()
    path.write_text(lines[0].replace('"a"', '"z"') + "\n" + lines[1] + "\n", encoding="utf-8")
    with pytest.raises(ValueError):
        AuditLog(path)
