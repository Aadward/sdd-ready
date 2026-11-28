---
sdd:
  kind: domain
  scope: greeting
  confidence: decided
  sources:
    - src/**
    - tests/**
  verified: 2026-01-15
---

# Domain: greeting

## Bounded context

- Owns: rendering a greeting.
- Depends on: none.
- Does not own: delivery channels.

## Entities and lifecycle

| Entity | States | Transitions |
|---|---|---|
| Greeting | rendered | none |

## Invariants

- A greeting always includes the supplied name.

## Business rules

| ID | Rule | Evidence | Test | Status |
|---|---|---|---|---|
| BR-GREET-001 | A greeting begins with "Hello". | `src/app.py` | `tests/test_app.py` | verified |
