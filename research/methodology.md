# Research Methodology & Constitutional Focus

IDECON 3x7 (Ideas Constitucionales) leads the research behind MentorIA GovDesk, working side by side with DisierTECH, which leads the project and builds the software.

## From constitutional guarantees to software requirements

| Guarantee | Requirement in the software |
|---|---|
| Legality and legal certainty | The agent states only what a regulation states, and cites the article |
| Right to petition | Any resident can file a request in plain language and receives a case number |
| Access to public information | Requesting information is a built-in procedure; unanswered questions are counted and surfaced |
| Due process and accountability | Human review of every request; tamper-evident record of every step |
| Equality | Plain-language channel; refusal and abandonment rates measured so unequal outcomes become visible |
| Privacy | Personal data kept out of logs; nothing leaves the server by default |

## Research questions

1. **Fidelity.** How accurately can retrieval, and language models constrained to cite retrieved articles, convey a regulation without altering its legal meaning?
2. **Access.** Does a conversational channel raise completion rates for municipal procedures among people underserved by offices and web portals?
3. **Trust.** Does showing the legal source of every answer, and admitting when there is none, change residents' trust in local government?

## What can be measured today

- Retrieval accuracy and abstention on a golden question set (`govdesk eval`). The bundled [set](../evals/golden.json) covers fictional regulations and serves as a regression check, not as evidence about real use.
- Refusal rate, completion and abandonment per procedure and field (`govdesk stats`).

## What needs a pilot

- A golden set written by residents and reviewed by lawyers for a real municipality.
- Human rating of generated answers for faithfulness, compared with verbatim quotes.
- Completion rates against the existing channel, by neighbourhood and by channel.
- Surveys on understanding and trust.

Findings will be published in this directory, including negative results.

---
**[⬅️ Back to README](../README.md)**
