---
sdd:
  kind: quality
  scope: global
  confidence: mixed
  sources:
    - src/**
    - tests/**
    - .github/workflows/**
  verified: <YYYY-MM-DD>
---

# Quality

<!-- Keep ≤150 lines. How we know it works, not test code. -->

## Test layers

| Layer | Location | Command | Covers |
|---|---|---|---|
| unit |  |  |  |
| integration |  |  |  |
| e2e |  |  |  |

## Build & runtime

| Fact | Value | Evidence |
|---|---|---|
| Build tool | <tool + version> |  |
| Runtime | <runtime + version> |  |
| Build command |  |  |
| Test command |  |  |
| Run command |  |  |
| DB / containers |  |  |
| External services |  |  |
| Locale / timezone / encoding |  |  |

## Observed runs

Only actual runs count; mark compile-only, skipped/zero-test, or context-start-only runs as `UNVERIFIED`, not observed.

| Date | Command / smoke | Environment | Result (executed count) | Did not cover |
|---|---|---|---|---|
|  |  |  |  |  |

## Gates

| Gate | Command | Blocking? | Notes |
|---|---|---|---|
| test |  | yes |  |
| lint |  | yes |  |
| typecheck |  | yes |  |
| build |  | yes |  |

## Rule → test map

| Rule | Test | Status |
|---|---|---|
| BR-<CTX>-001 |  | covered / no test |

## Risk areas

- <Flaky tests, expensive setup, manual-only flows, security-sensitive paths.>

## Acceptance format

Use Given/When/Then or EARS. Each acceptance criterion must be testable; the SDD framework maps it to its own spec/plan.

```md
- Given <state>
- When <action>
- Then <observable result>
```
