# Municipal Pilot Guidelines

A pilot is rolled out in phases so that each one can be evaluated, and stopped, before the next adds risk.

## Phase 0: Agreement

- Name a responsible official and a technical contact.
- Decide where the software runs and who can read tickets and audit logs.
- Decide whether a language model is used at all. The default mode needs none and sends no data outside the server.
- Confirm the legal basis for processing citizens' data and the retention period.

## Phase 1: Procedure mapping

1. **Pick two or three high-friction procedures** with public, written rules.
2. **Convert the regulations** to the data format: one Markdown file per regulation, one heading per article ([example](../src/govdesk/sample_data/villa_ejemplo)). The text must be the official wording.
3. **Write 30 or more test questions** as real residents would ask them, each with the article that answers it, plus questions the agent should refuse. Run `govdesk eval`.
4. **Fill `synonyms.json`** with the everyday words that the evaluation shows are missing.

## Phase 2: Read-only deployment

1. Deploy with an empty `procedures.json`: the agent answers questions and cannot file anything.
2. Review `govdesk stats` weekly. Questions with no legal basis reveal what the municipality has not published or explained.
3. Have a lawyer or the responsible department review a sample of answers.

## Phase 3: Request filing

1. Implement `TicketingBackend` for the municipality's system, or start with the local mock and manual transfer.
2. Enable one procedure. Every request enters as *pendiente de revisión humana* and a public servant accepts or corrects it.
3. Track per field where residents abandon the form, and simplify the procedure itself where possible.

## Exit criteria

Before widening the pilot, the municipality should be satisfied with: the share of wrong citations found in review, the refusal rate, completion rates, and the absence of privacy incidents.

---
**[⬅️ Back to README](../README.md)**
