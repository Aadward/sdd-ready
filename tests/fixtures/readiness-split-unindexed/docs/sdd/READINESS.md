---
sdd:
  kind: readiness-index
  scope: monorepo
  contexts: [billing]
  confidence: mixed
  sources:
    - docs/PROJECT.md
    - docs/sdd/readiness/billing.md
    - docs/sdd/readiness/payments.md
  verified: 2026-11-28
---

# Project Readiness — index

The index is incomplete: `payments` has a report file but is missing from
`sdd.contexts`, so the repository cannot tell whether the report is current.

| Context | Level | Report |
|---|---|---|
| billing | L2 | `docs/sdd/readiness/billing.md` |
