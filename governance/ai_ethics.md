# AI Ethics & Governance

A system that speaks for a government must be held to a higher standard than a commercial chatbot. This page states what the software enforces today, what depends on how it is deployed, and what is not solved.

## Enforced in code (and covered by tests)

| Commitment | How |
|---|---|
| **Disclosure.** People know they are talking to a machine. | The greeting and every answer say so. |
| **Legal grounding.** The agent states only what a regulation states. | Answers are built from retrieved articles and always list them. Generated text without valid citations is discarded. |
| **Abstention.** No legal basis, no answer. | Weak retrieval produces a refusal and a pointer to a human channel. |
| **Consent.** Nothing is filed by surprise. | A summary and an explicit "sí" are required. Cancelling discards the data. |
| **Human oversight.** A machine does not open official cases alone. | Every request starts as pending human review. |
| **Access to a person.** | "Hablar con una persona" works at any point; repeated validation failures hand off automatically. |
| **Data minimisation.** | Answers to personal fields are never logged; free text is filtered for e-mails, ID and phone numbers. Status lookups return no personal data. |
| **Accountability.** | Every step is in a hash-chained audit log that reveals edits. |
| **Predictability.** | Actions are chosen by deterministic rules, never by a language model. |

## Depends on the deployment

- **Data residency and model choice.** The default mode sends nothing outside the server. If a municipality enables a hosted language model, citizens' questions are sent to that provider; whether that is lawful is a decision for the municipality under its data-protection law. Self-hosted models are supported for this reason.
- **Retention.** Tickets and audit logs are files the operator controls; retention periods must be set by the municipality.
- **Audit log custody.** The hash chain shows tampering but cannot prevent a rewrite by someone with full access. The log should be copied to storage the application cannot modify.
- **Authentication.** The demo has none. Procedures that need proof of identity require an identity integration first.

## Not solved yet

- **Faithfulness of generated answers.** The citation check confirms which articles an answer points to, not that every sentence is faithful to them.
- **Fairness across ways of speaking.** Retrieval depends on vocabulary. People who phrase things in ways the synonym list does not cover get more refusals. This has to be measured with real users and corrected continuously.
- **Accessibility.** The web page has not had a formal accessibility audit; there is no voice or low-literacy channel yet.
- **Languages.** Only Spanish is supported.
- **Outdated regulation.** The agent quotes what it was given. Keeping the regulation files current is an organisational duty, and the project does not yet track validity dates.

Reports of harm or bias are welcome as issues; security and privacy problems go through [SECURITY.md](../SECURITY.md).

---
**[⬅️ Back to README](../README.md)**
