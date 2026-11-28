---
sdd:
  kind: architecture
  scope: global
  confidence: decided
  sources:
    - src/**
  verified: 2026-01-15
---

# Architecture

## Boundaries

- `src/app.py` is the only application module.

## Flows

1. A caller imports `greeting`.
2. The function formats and returns a message.

## Non-functional requirements

- No dependencies.
- No network access.
