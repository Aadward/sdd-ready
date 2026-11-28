---
sdd:
  kind: readiness-index
  scope: monorepo
  contexts: [billing, payments]
  confidence: mixed
  sources:
    - docs/PROJECT.md
    - docs/sdd/readiness/billing.md
    - docs/sdd/readiness/payments.md
  verified: 2026-11-28
---

# Project Readiness — index

Each bounded context has its own report, level, score table, and gap list.
This index deliberately has no global `Level:` line and no score table.

| Context | Level | Report |
|---|---|---|
| billing | L2 | `docs/sdd/readiness/billing.md` |
| payments | L1 | `docs/sdd/readiness/payments.md` |
