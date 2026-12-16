# System Architecture Overview

The platform separates four concerns so each can be replaced without touching the others: the channel the citizen uses, the knowledge the agent may quote, the rules that decide what it does, and the municipal systems it writes to.

## Layers and where they live

| Layer | Responsibility | Code | Status |
|---|---|---|---|
| Channels | Terminal, web page, JSON API | `cli.py`, `server.py`, `web/` | Implemented (demo grade) |
| Knowledge | Regulations indexed by article, ranked with BM25 | `knowledge.py`, `text.py` | Implemented |
| Answering | Quote or rephrase retrieved articles, with a citation check | `llm.py`, `provider_*.py` | Implemented |
| Orchestration | Intent rules and the procedure state machine | `intent.py`, `agent.py`, `procedures.py` | Implemented |
| Back ends | Ticketing interface and local mock | `backends.py` | Mock only |
| Audit & analytics | Hash-chained log, privacy filter, friction statistics | `audit.py`, `privacy.py`, `stats.py` | Implemented |
| Identity, scheduling, WhatsApp, dashboards | | | Planned, see the [roadmap](../roadmap/milestones.md) |

## Request flow

1. The message is logged with personal data removed.
2. If the session is in the middle of a procedure, the message is treated as the answer to the current field and validated.
3. Otherwise rules classify it: greeting, hand-off to a person, case status, start a procedure, or a question.
4. For a question, the best-matching articles are retrieved. If the match is weak, the agent abstains.
5. The answer provider produces text. It is shown only if it cites the retrieved articles; otherwise the articles are quoted verbatim.
6. For a procedure, the agent collects and validates each field, shows a summary, and files the request only after confirmation. The request starts as pending human review.

## Design choices

- **Rules decide, models phrase.** A language model, when configured, never selects actions. This keeps behaviour predictable and explainable to an auditor.
- **No dependencies in the core.** A municipal IT team can read the whole package and run it on a modest server without internet access.
- **A municipality is data, not code.** Regulations, procedures and vocabulary are plain files.

<details>
<summary>Original concept illustration</summary>
<div align="center">
  <img src="../assets/system_architecture.png" alt="Concept illustration of the target architecture" width="80%">
</div>
</details>

---
**[⬅️ Back to README](../README.md)** | **[Next: AI Agent Layer ➡️](ai_agent_layer.md)**
