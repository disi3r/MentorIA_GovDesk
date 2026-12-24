<p align="center">
  <a href="https://disier.tech"><img src="assets/disiertech_logo.png" alt="DisierTECH" width="120"></a>
</p>

<h1 align="center">MentorIA GovDesk</h1>

<p align="center">
  <strong>The intelligent digital front door for municipal public services.</strong>
</p>

<p align="center">
  <em>An open-source assistant that explains municipal procedures by quoting the regulation,<br>
  and files requests only with the citizen's confirmation and a public servant's review.</em>
</p>

<p align="center">
  <a href="https://github.com/disi3r/MentorIA_GovDesk/actions/workflows/ci.yml"><img src="https://github.com/disi3r/MentorIA_GovDesk/actions/workflows/ci.yml/badge.svg" alt="CI"></a>
  <a href="#status"><img src="https://img.shields.io/badge/status-alpha-orange?style=flat-square" alt="Status: alpha"></a>
  <a href="LICENSE"><img src="https://img.shields.io/badge/license-Apache--2.0-blue?style=flat-square" alt="License: Apache 2.0"></a>
  <img src="https://img.shields.io/badge/python-3.10%2B-blue?style=flat-square" alt="Python 3.10+">
  <img src="https://img.shields.io/badge/dependencies-none-success?style=flat-square" alt="No runtime dependencies">
</p>

<p align="center">
  <a href="#how-it-is-built"><img src="https://img.shields.io/badge/architecture-cited%20retrieval%20%2B%20guided%20workflows-8A2BE2?style=flat-square" alt="Architecture: cited retrieval and guided workflows"></a>
  <a href="FOUNDATION.md"><img src="https://img.shields.io/badge/focus-GovTech%20%7C%20AI%20for%20impact-success?style=flat-square" alt="Focus: GovTech and AI for impact"></a>
  <a href="https://disier.tech"><img src="https://img.shields.io/badge/led%20by-DisierTECH-0b5ed7?style=flat-square" alt="Led by DisierTECH"></a>
  <a href="https://idecon.org"><img src="https://img.shields.io/badge/in%20partnership%20with-IDECON%203x7-orange?style=flat-square" alt="In partnership with IDECON 3x7"></a>
</p>

<p align="center">
  Led by <a href="https://disier.tech"><strong>DisierTECH</strong></a> · Lead developer: <a href="https://github.com/disi3r"><strong>Daniel Sánchez</strong></a> · In partnership with <a href="https://idecon.org"><strong>IDECON 3x7</strong></a>
</p>

<p align="center">
  <a href="#quick-start">Quick start</a> ·
  <a href="#explore-the-repository">Documentation</a> ·
  <a href="https://mentoria.idecon.org">Front-end prototype</a> ·
  <a href="#get-involved">Get involved</a> ·
  <a href="README.es.md">Leer en español</a>
</p>

---

## Contents

1. [Status](#status)
2. [Why: administrative friction](#why-administrative-friction)
3. [What it does today](#what-it-does-today)
4. [Quick start](#quick-start)
5. [Adapting it to a real municipality](#adapting-it-to-a-real-municipality)
6. [Optional language models](#optional-language-models)
7. [How it is built](#how-it-is-built)
8. [Explore the repository](#explore-the-repository)
9. [Get involved](#get-involved)
10. [Leadership and partners](#leadership-and-partners)

---

## Status

**Alpha.** The code in this repository runs, is tested, and ships with a *fictional* municipality so anyone can try it. It has **not** been deployed in a real municipality yet. The first pilot is the next milestone on the [roadmap](roadmap/milestones.md), and municipalities, civic-tech developers and public servants are invited to help get there.

## Why: administrative friction

Municipal procedures impose a "time tax": requirements are written in legal language, scattered across offices, and explained differently by each clerk. People with less time, money or schooling pay the most. Chatbots that improvise answers make this worse, because a wrong deadline or fee can cost someone a right.

GovDesk takes the opposite approach. It may only say what a regulation says, it shows which article it is quoting, and when it finds no legal basis it says so and points to a person.

## What it does today

- **Answers with citations.** Regulations are indexed article by article. Every answer names the article it comes from.
- **Abstains when it should.** If no article covers the question, it declines instead of guessing. On the bundled test set it abstains on 10 of 10 out-of-scope questions.
- **Guides a procedure step by step.** It collects the required data, validates it, shows a summary, and files the request only after an explicit "sí".
- **Keeps a human in the loop.** Everything it files starts as *pendiente de revisión humana*.
- **Leaves an audit trail.** Every step is written to a hash-chained log with personal data removed, and `govdesk audit-verify` detects edits.
- **Reports friction.** `govdesk stats` shows which questions had no legal basis and at which form field people gave up, which is the data a municipality needs to fix the procedure itself.
- **Runs offline with zero dependencies.** The default mode quotes articles verbatim and needs no API key. A language model is optional and is only used to rephrase; its output is discarded unless it cites the retrieved articles.

<div align="center">
  <img src="assets/demo_chat.png" alt="GovDesk answering with a citation and abstaining on an out-of-scope question" width="420">
  <p><em>The bundled web demo: a cited answer, then an abstention.</em></p>
</div>

## Quick start

Requires Python 3.10 or newer. No other dependencies.

```bash
git clone https://github.com/disi3r/MentorIA_GovDesk.git
cd MentorIA_GovDesk
pip install -e .
govdesk chat
```

Other entry points:

```bash
govdesk ask "¿Cuánto cuesta registrar un negocio?"
govdesk serve                       # chat page and JSON API on http://127.0.0.1:8000
govdesk eval evals/golden.json      # retrieval and abstention scores
govdesk --audit-log audit.jsonl chat
govdesk stats audit.jsonl
govdesk audit-verify audit.jsonl
```

The demo municipality, **Villa Ejemplo, does not exist**. Its ordinances were written for this project and are not legal guidance for anywhere.

## Adapting it to a real municipality

A municipality is a folder of plain files, with no code changes:

| File | Content |
|---|---|
| `municipality.json` | Name, case-number prefix, human service channel |
| `normativa/*.md` | One file per regulation, one `## Artículo N. Título` heading per article |
| `procedures.json` | Procedures the agent may start, and the fields to collect |
| `synonyms.json` | Everyday words mapped to the regulation's vocabulary ("cuesta" → "tasa") |

Copy [`src/govdesk/sample_data/villa_ejemplo`](src/govdesk/sample_data/villa_ejemplo), replace the contents, and run `govdesk --data path/to/folder chat`. See the [pilot guidelines](public-sector-integration/pilot_guidelines.md).

## Optional language models

```bash
# Claude
pip install -e ".[anthropic]"
export GOVDESK_PROVIDER=anthropic

# Any OpenAI-compatible endpoint, including self-hosted open-weight models
export GOVDESK_PROVIDER=openai-compatible
export GOVDESK_OPENAI_BASE_URL=http://localhost:11434/v1
export GOVDESK_OPENAI_MODEL=your-model
```

Credentials are read from the provider's standard environment variables. In every mode the model never decides what the agent *does*: intent, validation and filing are deterministic rules. See [AI agent layer](architecture/ai_agent_layer.md).

## How it is built

```
citizen ── CLI / web / API ──► GovDeskAgent (state machine)
                                 ├─ intent rules            intent.py
                                 ├─ KnowledgeBase (BM25)    knowledge.py   ◄─ normativa/*.md
                                 ├─ answer provider         llm.py         (extractive | Claude | OpenAI-compatible)
                                 ├─ procedures + validators procedures.py  ◄─ procedures.json
                                 ├─ ticketing back end      backends.py    (mock; implement for your system)
                                 └─ audit log               audit.py       ─► stats.py
```

<details>
<summary>Original concept illustration</summary>
<div align="center">
  <img src="assets/system_architecture.png" alt="Concept illustration of the target architecture" width="80%">
</div>
</details>

## Explore the repository

| Area | Start here |
|---|---|
| **Code** | [`src/govdesk`](src/govdesk) (the package) · [`tests`](tests) · [`evals/golden.json`](evals/golden.json) (evaluation set) |
| **Architecture & technology** | [System overview](architecture/overview.md) · [AI agent layer](architecture/ai_agent_layer.md) · [Back-end integrations](architecture/integrations.md) |
| **Civic impact & governance** | [Public value](impact/public_value.md) · [Scalability](impact/scalability.md) · [AI ethics, privacy and known limits](governance/ai_ethics.md) |
| **Research** | [Methodology: from constitutional guarantees to software requirements](research/methodology.md) |
| **Implementation & pilots** | [Getting started](prototype/getting_started.md) · [Municipal pilot guidelines](public-sector-integration/pilot_guidelines.md) · [Roadmap](roadmap/milestones.md) · [Foundation & strategy](FOUNDATION.md) |
| **Project** | [Contributing](CONTRIBUTING.md) · [Governance](GOVERNANCE.md) · [Security](SECURITY.md) · [Code of Conduct](CODE_OF_CONDUCT.md) · [Changelog](CHANGELOG.md) |

## Get involved

Issues and pull requests are welcome in Spanish or English. Start with [CONTRIBUTING.md](CONTRIBUTING.md); security reports go through [SECURITY.md](SECURITY.md).

We are looking for:

1. **Municipalities** willing to run a first read-only pilot. See the [pilot guidelines](public-sector-integration/pilot_guidelines.md).
2. **Civic-tech developers.** Useful first contributions: a real (public) municipal regulation converted to the data format, more golden questions, a ticketing back end, accessibility fixes in the web page.
3. **Public servants and legal experts** who can check that answers match how a procedure really works.
4. **Technology and philanthropic partners** who want open GovTech infrastructure to exist.

## Leadership and partners

**[DisierTECH](https://disier.tech) leads MentorIA GovDesk.** It owns the product direction, the architecture, the releases and the day-to-day maintenance of this repository. The lead developer and lead maintainer is **Daniel Sánchez** ([@disi3r](https://github.com/disi3r)).

**[IDECON 3x7](https://idecon.org)** (Ideas Constitucionales), an institution dedicated to constitutional thought and the social and democratic rule of law, is the project's institutional partner. It contributes the constitutional and administrative-law research that defines what the assistant is allowed to say and do.

The two organizations work side by side: DisierTECH builds and maintains the technology, IDECON 3x7 grounds it in rights (petition, access to public information, due process). How decisions are made is described in [GOVERNANCE.md](GOVERNANCE.md).

<div align="center">
  <a href="https://idecon.org"><img src="assets/idecon_logo_white.png" alt="IDECON 3x7" width="160"/></a>
</div>

Licensed under [Apache 2.0](LICENSE).
