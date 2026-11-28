---
sdd:
  kind: feature-readiness
  scope: <context>
  confidence: mixed
  sources:
    - docs/PROJECT.md
    - docs/domain/**
    - docs/ARCHITECTURE.md
    - docs/QUALITY.md
    - docs/INDEX.md
    - src/main/**
    - src/test/**
  verified: <YYYY-MM-DD>
  baseline: <git-commit>
---

# Feature Readiness: <feature>

- Verdict: <verdict>
- Contexts: 
- Scope/non-goal check: <none / conflicts with PROJECT.md ...>
- Assessed at: <commit/date>

Use exactly one of `READY`, `READY_WITH_ASSUMPTIONS`, or `NOT_READY`; a menu such as `READY / NOT_READY` is invalid.

## Scores

| Dimension | Score (0–2) | Evidence |
|---|---|---|
| Requirement clarity |  |  |
| Domain context |  |  |
| Technical context |  |  |
| Verification context |  |  |
| Decision completeness |  |  |

## Contract-change gate (only for transport/protocol/payload/client changes)

| Decision | Status | Evidence |
|---|---|---|
| Snapshot vs incremental framing |  |  |
| Field mapping old → new (added/removed/renamed; derived; identity) |  |  |
| Normalization/fallback (sentinel vs display, null/default) |  |  |
| Client state/reconnect (replace/dedupe/reload; dictionary/coordinates) |  |  |
| Old/sibling endpoint retirement (keep/replace/retire) |  |  |
| Test/manual assets to update/delete |  |  |

## Security-change gate (only for access-decision changes)

| Decision | Applies? / status | Satisfied by / evidence | If unresolved |
|---|---|---|---|
| Activation/wiring + fail-closed coverage |  |  |  |
| Default state + enablement/migration |  |  |  |
| Role model + endpoint→role matrix (affected endpoints, public exceptions, ADMIN scope) |  |  |  |
| Identity store + first-admin bootstrap + provisioning (multi-role, repository parity) |  |  |  |
| Authority contract (same store, enabled, role prefix/normalization) |  |  |  |
| 401 vs 403, `WWW-Authenticate`, CSRF/session, CORS/preflight |  |  |  |
| Client/test/fixture migration + auth-enabled negative tests |  |  |  |
| Credential storage/hashing + transport security |  |  | N/A or security-debt |

## Assumptions

| ID | Assumption | Impact | How verified |
|---|---|---|---|
| A-001 |  |  |  |

## Gaps

| ID | Missing | Target doc | Why needed | Blocking? | Suggested question/source |
|---|---|---|---|---|---|
| G-001 |  |  |  |  |  |

## Suggested next action

- `bootstrap --scope <context>`
- `refresh --focus docs/domain/<context>.md#<section>`
- or `EXTERNAL`: ask <owner> for <fact>
