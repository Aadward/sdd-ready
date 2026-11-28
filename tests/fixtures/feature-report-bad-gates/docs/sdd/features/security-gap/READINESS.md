---
sdd:
  kind: feature-readiness
  scope: global
  confidence: mixed
  sources:
    - docs/PROJECT.md
    - src/**
    - test/**
  verified: 2026-01-16
  baseline: clean-fixture
---

# Feature Readiness: Security gate gap

- Verdict: READY
- Contexts: global
- Scope/non-goal check: none
- Assessed at: clean fixture

## Scores

| Dimension | Score (0–2) | Evidence |
|---|---|---|
| Requirement clarity | 2 | One-sentence request. |
| Domain context | 2 | `docs/DOMAIN.md` |
| Technical context | 2 | `docs/ARCHITECTURE.md` |
| Verification context | 2 | `docs/QUALITY.md` |
| Decision completeness | 2 | No open decisions. |

## Security-change gate

| Decision | Applies? / status | Satisfied by / evidence | If unresolved |
|---|---|---|---|
| Activation/wiring + fail-closed coverage | applies | explicit switch | blocking |
| Default state + enablement/migration | applies | default off | blocking |
| Role model + endpoint→role matrix (affected endpoints, public exceptions, ADMIN scope) | applies | `docs/ARCHITECTURE.md` | blocking |
| Identity store + first-admin bootstrap + provisioning (multi-role, repository parity) | applies | bootstrap admin | blocking |
| Authority contract (same store, enabled, role prefix/normalization) | applies | same store | blocking |
| 401 vs 403, `WWW-Authenticate`, CSRF/session, CORS/preflight | applies |  | blocking |
| Client/test/fixture migration + auth-enabled negative tests | applies | negative tests added | blocking |

## Assumptions

| ID | Assumption | Impact | How verified |
|---|---|---|---|
| A-001 | Export is a read-only operation. | Low. | Code review. |

## Gaps

| ID | Missing | Target doc | Why needed | Blocking? | Suggested question/source |
|---|---|---|---|---|---|
| G-001 | none | - | - | no | - |
