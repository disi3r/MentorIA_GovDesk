# Scalability Strategy

A core objective of MentorIA GovDesk is to build a system that can scale beyond a single municipal pilot. The architecture is designed for rapid deployment across diverse public administrations.

## 1. One instance per municipality
Today each municipality runs its own instance with its own data folder, tickets and audit log, which gives data isolation by construction. A shared multi-tenant service is a possible later step, not something the current code provides.

## 2. A municipality is a folder of files
The agent's logic is the same everywhere. Onboarding a municipality means writing its regulations, procedures and vocabulary in the [data format](../src/govdesk/sample_data/villa_ejemplo/README.md); no code changes and no model training are needed. The honest cost is editorial: converting regulations faithfully and keeping them current takes legal staff time.

## 3. National and International Expansion
Because bureaucratic challenges are universal, the framework developed by DisierTECH and IDECON 3x7 is intended to be legally adaptable. Language support is currently Spanish only: tokenisation, stop words, intent rules and messages would need work for other languages. The separation of the conversational layer from the local municipal backend APIs ensures that expanding to a new city—or even a new country—is primarily an integration and configuration exercise rather than a software rewrite.

---
**[⬅️ Back to Public Value](public_value.md)** | **[Return to README](../README.md)**
