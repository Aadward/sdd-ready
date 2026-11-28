---
sdd:
  kind: domain
  scope: billing
  confidence: decided
  sources:
    - src/**
    - test/**
  verified: 2026-11-28
---

# Domain: billing

## Bounded context

- Owns: invoice totals.
- Depends on: none.
- Does not own: payment capture.

## Invariants

- An invoice total is the sum of its line items.

## Business rules

| ID | Rule | Evidence | Test | Status |
|---|---|---|---|---|
| BR-BILL-001 | Totals include every line item. | `src/app.py` | `test/test_app.py` | verified |
