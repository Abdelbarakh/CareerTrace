# Case study

## Problem
Application updates are scattered across inboxes and long email threads; manual spreadsheet updates are tedious and error-prone.

## Approach
A local CLI uses read-only Gmail or MBOX input, explainable rule-based classification, SQLite deduplication and Excel reports. A private loopback dashboard exposes the local results; a separate static public mode demonstrates the experience with fictional records or an empty state.

## Engineering decisions
- SQLite rather than a hosted mailbox database: simpler deployment and reduced data exposure, with no encryption at rest built in.
- Rules rather than an LLM: inspectable behavior, no external inference service or API cost, but reduced language/context coverage.
- OAuth rather than mailbox passwords: delegated Gmail read-only access. Every user manages their own consent/client.
- Static public demo rather than a shared Gmail backend: an accessible portfolio demonstration without exposing credentials or real application history.

## Contribution and verification
Personal side project developed in an AI-assisted workflow. The exact human/AI authorship split is not independently established by the archive. Tests cover synthetic inputs and dashboard behavior; CI checks are reproducible without a mailbox. No measured classification accuracy, live Gmail validation or production deployment claim.

## Limitations
App grouping depends on IDs and threading clues, dates are partial, rules can miss or misclassify messages, and the dashboard is a local single-user tool. See [roadmap](../ROADMAP.md) and [security](SECURITY.md) for follow-up work.
