"""Service-demand and friction statistics derived from the audit log.

These are the numbers a municipality needs to fix its own procedures: what
people ask that the regulations do not answer, and at which question people
give up on a form.
"""

from __future__ import annotations

from collections import Counter, defaultdict
from typing import Any


def summarize(events: list[dict[str, Any]]) -> dict[str, Any]:
    intents: Counter[str] = Counter()
    kinds: Counter[str] = Counter()
    procedures: dict[str, dict[str, Any]] = defaultdict(
        lambda: {
            "started": 0,
            "submitted": 0,
            "cancelled": 0,
            "abandoned": 0,
            "dropped_at": Counter(),
            "rejected": Counter(),
        }
    )
    open_field: dict[str, tuple[str, str]] = {}

    for event in events:
        kind, data, session = event["kind"], event["data"], event["session"]
        kinds[kind] += 1
        if kind == "intent":
            intents[data["intent"]] += 1
        elif kind == "procedure_started":
            procedures[data["procedure"]]["started"] += 1
        elif kind == "field_prompted":
            open_field[session] = (data["procedure"], data["field"])
        elif kind == "field_rejected":
            procedures[data["procedure"]]["rejected"][data["field"]] += 1
        elif kind == "ticket_created":
            procedures[data["procedure"]]["submitted"] += 1
            open_field.pop(session, None)
        elif kind == "procedure_cancelled":
            entry = procedures[data["procedure"]]
            entry["cancelled"] += 1
            entry["dropped_at"][data["field"]] += 1
            open_field.pop(session, None)

    # Sessions that were asked something and never came back.
    for procedure, field_name in open_field.values():
        procedures[procedure]["abandoned"] += 1
        procedures[procedure]["dropped_at"][field_name] += 1

    answered, abstained = kinds["answer"], kinds["abstained"]
    return {
        "sessions": len({e["session"] for e in events}),
        "messages": kinds["message"],
        "intents": dict(intents),
        "questions_answered": answered,
        "questions_without_legal_basis": abstained,
        "ungrounded_answers_discarded": kinds["ungrounded_answer_discarded"],
        "procedures": {
            name: {**entry, "dropped_at": dict(entry["dropped_at"]), "rejected": dict(entry["rejected"])}
            for name, entry in procedures.items()
        },
    }


def render(summary: dict[str, Any]) -> str:
    lines = [
        f"Sessions: {summary['sessions']}   Messages: {summary['messages']}",
        f"Questions answered with a citation: {summary['questions_answered']}",
        f"Questions with no legal basis found: {summary['questions_without_legal_basis']}",
        f"Generated answers discarded as ungrounded: {summary['ungrounded_answers_discarded']}",
        "Intents: " + (", ".join(f"{k}={v}" for k, v in sorted(summary["intents"].items())) or "none"),
    ]
    for name, entry in summary["procedures"].items():
        lines.append(
            f"\n{name}: started {entry['started']}, submitted {entry['submitted']}, "
            f"cancelled {entry['cancelled']}, abandoned {entry['abandoned']}"
        )
        for field_name, count in sorted(entry["dropped_at"].items(), key=lambda kv: -kv[1]):
            lines.append(f"  dropped at '{field_name}': {count}")
        for field_name, count in sorted(entry["rejected"].items(), key=lambda kv: -kv[1]):
            lines.append(f"  invalid answers at '{field_name}': {count}")
    return "\n".join(lines)
