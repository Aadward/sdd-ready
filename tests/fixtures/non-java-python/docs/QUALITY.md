---
sdd:
  kind: quality
  scope: global
  confidence: decided
  sources:
    - tests/**
    - src/**
  verified: 2026-01-15
---

# Quality

## Test layers

| Layer | Location | Command | Covers |
|---|---|---|---|
| unit | `tests/` | `python -m pytest` | greeting output |

## Gates

| Gate | Command | Blocking? |
|---|---|---|
| test | `python -m pytest` | yes |

## Observed runs

| Date | Command | Result |
|---|---|---|
| 2026-01-15 | `python -m pytest` | 1 test passed |

## Risk areas

- The fixture has no integration or end-to-end coverage.
