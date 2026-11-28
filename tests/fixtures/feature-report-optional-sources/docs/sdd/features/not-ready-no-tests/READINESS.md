---
sdd:
  kind: feature-readiness
  scope: global
  confidence: mixed
  sources:
    - docs/PROJECT.md
    - src/**
  verified: 2026-01-16
  baseline: optional-sources-fixture
---

# Feature Readiness: Not ready without tests

- Verdict: NOT_READY
- Contexts: global
- Scope/non-goal check: none
- Assessed at: optional-sources fixture

## Scores

| Dimension | Score (0–2) | Evidence |
|---|---|---|
| Requirement clarity | 2 | One-sentence request. |
| Domain context | 2 | `docs/DOMAIN.md` |
| Technical context | 1 | No architecture boundary recorded. |
| Verification context | 1 | No automated test suite exists yet. |
| Decision completeness | 2 | No open decisions. |

## Assumptions

| ID | Assumption | Impact | How verified |
|---|---|---|---|
| A-001 | Export is a read-only operation. | Low. | Code review. |

## Gaps

| ID | Missing | Target doc | Why needed | Blocking? | Suggested question/source |
|---|---|---|---|---|---|
| G-001 | Automated verification path | `docs/QUALITY.md` | The feature cannot be verified without tests. | yes | Add a test or acceptance run. |
