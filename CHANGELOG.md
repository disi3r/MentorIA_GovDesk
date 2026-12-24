# Changelog

Format follows [Keep a Changelog](https://keepachangelog.com/); versions follow [Semantic Versioning](https://semver.org/).

## [Unreleased]

### Changed
- Project leadership: DisierTECH now leads MentorIA GovDesk, with Daniel Sánchez as lead developer, in partnership with IDECON 3x7. README, governance and package metadata updated.

### Added
- First runnable version of the `govdesk` Python package:
  article-level retrieval (BM25 with synonym groups) with citations and abstention;
  deterministic intent rules and procedure state machine with validation and explicit confirmation;
  mock ticketing back end where every request starts as pending human review;
  hash-chained audit log with personal data removed, and `audit-verify`;
  demand and friction statistics from the audit log;
  command-line interface, JSON API and web chat page using only the standard library;
  optional answer providers for Claude and OpenAI-compatible endpoints, with a citation check and extractive fallback.
- Fictional sample municipality (Villa Ejemplo) with four regulations and four procedures.
- Golden question set and `govdesk eval`.
- Test suite, lint configuration and CI.
- Apache 2.0 license, contributing guide, code of conduct, security policy and governance.

### Changed
- Documentation now separates what is implemented from what is planned.

## 2026-03-10
- Initial concept and design documents.
