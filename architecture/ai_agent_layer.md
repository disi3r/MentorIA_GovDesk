# AI Agent Layer & Knowledge System

## Knowledge base

- **Ingestion.** Each regulation is a Markdown file with an `id`, a `title` and one `## Artículo N. Título` heading per article. The article is the unit of retrieval and of citation.
- **Ranking.** Articles are ranked with BM25 over normalised, stemmed Spanish text. There is no vector database and no embedding model: for a municipality's body of ordinances, lexical search is transparent, reproducible and runs anywhere.
- **Synonyms.** Citizens say "¿cuánto cuesta?" and ordinances say "tasa". Each municipality maintains a small `synonyms.json` that maps everyday words to the regulation's vocabulary.
- **Abstention.** For each question the agent computes how much of it (weighted by term rarity) the best article covers. Below `MIN_COVERAGE` it answers that it found no legal basis and points to a human channel.

Limits: lexical retrieval misses paraphrases that no synonym covers, and the stemmer is crude. Semantic retrieval is a candidate improvement, provided it can run locally and keeps the abstention behaviour measurable.

## Answer providers

| Provider | What it does | Needs |
|---|---|---|
| `extractive` (default) | Quotes the top articles verbatim | Nothing |
| `anthropic` | Rephrases the articles in plain language with Claude | `pip install -e ".[anthropic]"` and credentials |
| `openai-compatible` | Same, through any `/chat/completions` endpoint, including self-hosted open-weight models | Endpoint URL and model name |

A generated answer is shown only if it cites at least one retrieved article and no article that was not retrieved. Otherwise it is discarded, the event is logged, and the verbatim quote is shown.

This check proves the answer *points at* the right articles. It does not prove that every sentence is faithful to them. Measuring faithfulness is an open [research question](../research/methodology.md), and until it is measured in a pilot, the extractive mode is the recommended default for production.

## Orchestration

- **Intent** is decided by rules in `intent.py`. A question never starts a procedure; only an explicit request does ("Quiero reportar un bache").
- **Procedures** are declared in `procedures.json`: fields, prompts, validators and which fields are personal data. The agent asks one field at a time, re-asks on invalid input, and hands off to a person after three failed attempts.
- **Confirmation.** The citizen sees a summary and must answer "sí" before anything is filed.
- **Human review.** Filed requests start as *pendiente de revisión humana*.

## Audit trail and analytics

Each step is an event in an append-only JSON Lines log; every event includes the hash of the previous one, so edits and deletions are detectable with `govdesk audit-verify`. Answers to fields marked as personal are never logged, and free text is filtered for e-mails, ID numbers and phone numbers.

`govdesk stats` turns the log into:

- questions answered with a citation, and questions with no legal basis (gaps in published regulation),
- per procedure: started, submitted, cancelled, abandoned,
- the field where people dropped out and the fields with most invalid answers.

Demand forecasting and dashboards are planned, not implemented.

<details>
<summary>Original concept illustration</summary>
<div align="center">
  <img src="../assets/rag_agent_concept.png" alt="Concept illustration" width="80%">
</div>
</details>

---
**[⬅️ Back to Architecture Overview](overview.md)** | **[Next: Integrations ➡️](integrations.md)**
