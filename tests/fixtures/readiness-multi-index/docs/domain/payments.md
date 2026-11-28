---
sdd:
  kind: domain
  scope: payments
  confidence: mixed
  sources:
    - src/**
    - test/**
  verified: 2026-11-28
---

# Domain: payments

## Bounded context

- Owns: payment capture.
- Depends on: billing totals.
- Does not own: invoice layout.

## Invariants

- A captured payment is never retried without an idempotency key.

## Business rules

| ID | Rule | Evidence | Test | Status |
|---|---|---|---|---|
| BR-PAY-001 | Capture requires an idempotency key. | `src/app.py` | `test/test_app.py` | inferred |
