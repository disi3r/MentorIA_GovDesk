# Project Foundation: Civic Impact & Collaboration

MentorIA GovDesk is both working software and a blueprint for how a municipality can offer automated guidance without giving up legal certainty or accountability.

## 1. Municipal pilots

The immediate goal is a first pilot with a real municipality, starting in read-only mode (answers only) and enabling request filing later. The [pilot guidelines](public-sector-integration/pilot_guidelines.md) describe the phases. A pilot should measure, at minimum:

- the share of questions answered with a citation versus questions with no legal basis,
- completion and abandonment per procedure and per form field,
- corrections made by public servants during human review.

The first two are already produced by `govdesk stats`.

## 2. Open collaboration

The code is open source under Apache 2.0, and the project needs more than programmers:

- **Developers:** retrieval, channels (web, WhatsApp, SMS), back-end connectors.
- **Civic-tech organisations:** connecting existing case-management and identity systems through the `TicketingBackend` interface.
- **Public servants and lawyers:** turning regulations into the data format and reviewing how they are explained.

See [CONTRIBUTING.md](CONTRIBUTING.md) and [GOVERNANCE.md](GOVERNANCE.md).

## 3. Applied research

IDECON 3x7 uses the project to study how constitutional guarantees (petition, access to information, due process) translate into software requirements. The [research methodology](research/methodology.md) lists the questions and what can already be measured. Results from pilots will be published in this repository.

## 4. Sustainability

The project seeks support from philanthropic and technology programmes for open-source and public-interest work. Its design keeps running costs low on purpose: the default mode needs no paid service, and any language model is optional and replaceable.

---
**[⬅️ Back to README](README.md)** | **[Next: System Architecture ➡️](architecture/overview.md)**
