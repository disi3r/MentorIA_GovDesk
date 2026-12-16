# Getting Started with the Prototype

## Install

Python 3.10 or newer. The core has no dependencies.

```bash
git clone https://github.com/disi3r/MentorIA_GovDesk.git
cd MentorIA_GovDesk
pip install -e ".[dev]"
```

## Try it

```bash
govdesk chat
```

Things to type, in the fictional municipality of Villa Ejemplo:

| Message | What it shows |
|---|---|
| `¿Cuánto cuesta registrar un negocio?` | A cited answer, then an offer to start the procedure |
| `¿Cómo saco un pasaporte?` | Abstention: no municipal regulation covers it |
| `Quiero reportar un bache` | A guided procedure with validation and confirmation |
| `VE-2026-000001` | Case status, with no personal data |
| `quiero hablar con una persona` | Hand-off to a human channel |

## Web page and API

```bash
govdesk serve
```

Open <http://127.0.0.1:8000>. The API is one endpoint:

```bash
curl -s http://127.0.0.1:8000/api/chat \
  -H 'Content-Type: application/json' \
  -d '{"message": "¿Cuánto cuesta registrar un negocio?"}'
```

The response includes `session_id`; send it back to continue the conversation. The server is for local use and pilots behind a reverse proxy: it has no authentication, rate limiting or TLS.

## Audit log and statistics

```bash
govdesk --audit-log audit.jsonl --tickets tickets.json chat
govdesk stats audit.jsonl
govdesk audit-verify audit.jsonl
```

## Quality checks

```bash
pytest
ruff check . && ruff format --check .
govdesk eval evals/golden.json
```

Current scores on the bundled set of 30 questions about the fictional regulations: the expected article is the top result for 18 of 20 answerable questions and is in the answer for 19 of 20; the agent abstains on 10 of 10 out-of-scope questions. This set is a regression check on demo data written by the project itself. It says nothing yet about performance on real regulations and real citizens' questions.

## Use it as a library

```python
from govdesk.agent import GovDeskAgent

agent = GovDeskAgent.from_directory()
reply = agent.handle(agent.new_session_id(), "¿Cuánto cuesta registrar un negocio?")
print(reply.text, reply.citations)
```

---
**[⬅️ Back to README](../README.md)**
