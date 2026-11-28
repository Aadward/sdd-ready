---
sdd:
  kind: decisions
  scope: global
  confidence: decided
  sources:
    - docs/PROJECT.md
  verified: 2026-01-15
---

# Decisions

## ADR-001: Keep the fixture dependency-free

- Status: accepted
- Context: the harness must run offline.
- Decision: use only the Python standard library.
- Consequences: the fixture does not exercise dependency management.
