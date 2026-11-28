---
sdd:
  kind: readiness
  scope: monorepo
  contexts: [billing, payments]
  confidence: mixed
  sources:
    - docs/PROJECT.md
    - docs/domain/billing.md
    - docs/domain/payments.md
    - src/**
    - test/**
  verified: 2026-11-28
---

# Project Readiness — monorepo

This report scores each bounded context independently. It deliberately has no
global `Level:` line and no global six-dimension score table: those would claim
one readiness level for two contexts with different evidence.

## billing

Level: L2

### Scores

| Dimension | Score (0–2) | Evidence | Gap |
|---|---|---|---|
| Product | 2 | `docs/PROJECT.md` | none |
| Domain | 2 | `docs/domain/billing.md` | none |
| Architecture & technical | 1 | `docs/ARCHITECTURE.md` | no container view |
| Verification | 2 | `docs/QUALITY.md` | none |
| Retrieval & freshness | 2 | `docs/INDEX.md` | none |
| Decision & autonomy | 1 | `docs/sdd/AUTONOMY.md` | no rollback rule |

### Calibration

| Feature | Type | Baseline | Verdict |
|---|---|---|---|
| F1 | CRUD + permission | fixture | pending |
| F2 | rule + boundary | fixture | pending |
| F3 | cross-module/integration | fixture | pending |

### Blocking gaps

- None.

### Evidence notes

- Product scope and non-goals come from the shared project doc.
- Billing rules are anchored in `docs/domain/billing.md`.
- No container view exists yet, so architecture is capped at 1.
- The verification path is the fixture test suite.
- Retrieval anchors exist for every billing capability.
- AUTONOMY has defaults but no explicit rollback rule.

### Top next actions

1. Add a container view for the billing boundary.
2. Add an explicit rollback rule to `docs/sdd/AUTONOMY.md`.
3. Keep the calibration rows pending until B assesses them.

### Residual risks

- Billing shares a database schema with payments.

### Gate

- [ ] 6 dimensions >= 2
- [ ] 3-feature calibration: at least 2/3 READY/READY_WITH_ASSUMPTIONS, 0 false READY
- [ ] No blocking unknown

## payments

Level: L1

### Scores

| Dimension | Score (0–2) | Evidence | Gap |
|---|---|---|---|
| Product | 2 | `docs/PROJECT.md` | none |
| Domain | 1 | `docs/domain/payments.md` | retry rules are scattered |
| Architecture & technical | 1 | `docs/ARCHITECTURE.md` | no container view |
| Verification | 1 | `docs/QUALITY.md` | no payment test run |
| Retrieval & freshness | 2 | `docs/INDEX.md` | none |
| Decision & autonomy | 1 | `docs/sdd/AUTONOMY.md` | no retry policy |

### Calibration

| Feature | Type | Baseline | Verdict |
|---|---|---|---|
| F1 | rule + boundary | fixture | pending |
| F2 | cross-module/integration | fixture | pending |
| F3 | CRUD + permission | fixture | pending |

### Blocking gaps

- Payment retry policy is undocumented.
- No observed payment test run exists.

### Evidence notes

- Product goals are shared with billing.
- Payment rules are partly inferred from code and need confirmation.
- The architecture boundary is directory-level only.
- No payment test command has an observed successful run.
- Retrieval anchors exist for the payment entry points.
- AUTONOMY does not define retry or refund defaults.

### Top next actions

1. Document the payment retry policy with examples.
2. Run the payment test suite and record the environment.
3. Resolve the open retry-policy question before scoring L2.

### Residual risks

- A failed payment can be retried twice if the client reconnects.

### Gate

- [ ] 6 dimensions >= 2
- [ ] 3-feature calibration: at least 2/3 READY/READY_WITH_ASSUMPTIONS, 0 false READY
- [ ] No blocking unknown
