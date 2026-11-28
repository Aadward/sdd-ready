---
sdd:
  kind: autonomy
  scope: global
  confidence: decided
  sources:
    - docs/PROJECT.md
  verified: 2026-01-15
---

# Context autonomy policy

## A. What A may infer without asking

- Facts supported by code and tests.
- Reversible internal changes.

## A. What A must ask before assuming

- Irreversible data changes.
- Public API breaking changes.

## Defaults when unsure

1. Preserve current behavior.
2. Record the assumption.

## B. Feature readiness

- B is non-interactive and reports gaps instead of asking questions.

## Stop conditions

- A blocking unknown has no safe default.
