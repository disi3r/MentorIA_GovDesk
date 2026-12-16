# Contributing / Cómo contribuir

Thank you for helping. Issues and pull requests are welcome in **Spanish or English**.
Gracias por ayudar. Se aceptan issues y pull requests en **español o inglés**.

## Ways to contribute

You do not need to be a programmer.

- **Public servants and lawyers:** convert a real, public municipal regulation into the [data format](src/govdesk/sample_data/villa_ejemplo/README.md), or review how the agent explains one.
- **Anyone:** add questions to [`evals/golden.json`](evals/golden.json), especially ones the agent answers badly or should refuse.
- **Developers:** see the open issues. Good starting points are a `TicketingBackend` for a real system, a WhatsApp or SMS channel, accessibility of the web page, and better Spanish stemming.

## Development setup

```bash
pip install -e ".[dev]"
pytest
ruff check .
ruff format --check .
govdesk eval evals/golden.json
```

CI runs the same commands on Python 3.10 to 3.13.

## Rules the code must keep

These are the project's guarantees. A change that weakens one needs an issue and discussion first.

1. An answer without a valid citation to a retrieved article is never shown.
2. When retrieval is weak the agent abstains; do not lower `MIN_COVERAGE` to pass a test.
3. A language model never chooses actions. Intent, validation and filing stay deterministic.
4. Nothing is filed without the citizen's explicit confirmation, and everything filed starts as pending human review.
5. Personal data never reaches the audit log.
6. The core package has no runtime dependencies. Integrations go behind optional extras.

Each rule has tests in `tests/`. New behaviour needs a test; a bug fix needs a test that fails without the fix.

## Pull requests

- Keep them small and focused on one change.
- Describe what changed and how you verified it.
- Never commit real citizens' data, real case numbers, credentials or audit logs. Sample data must be fictional or already public, and say which.
- By contributing you agree that your contribution is licensed under [Apache 2.0](LICENSE).

## Conduct

Participation is governed by the [Code of Conduct](CODE_OF_CONDUCT.md).
