# Readiness models

Two different readiness questions. Do not merge them.

## A. Project readiness (6 dimensions, 0–2)

| Dimension | 0 | 1 | 2 |
|---|---|---|---|
| Product | missing/contradictory | README only or partial goals | goals, users, scope, non-goals, constraints clear |
| Domain | no rules | scattered rules/terms | rules, invariants, terms, edge cases with evidence |
| Architecture & technical | no boundaries | directory/partial containers | boundaries, integrations, data, security, NFRs clear |
| Verification | no verification path | some tests runnable | commands, environment, data, observable results clear |
| Retrieval & freshness | no index | directory/partial anchors | INDEX anchors, sources, last verified dates complete |
| Decision & autonomy | no decisions | scattered ADRs/unknowns | ADRs, open items, AUTONOMY policy clear |

### Levels

- L0: any dimension 0.
- L1: all dimensions ≥1.
- L2: all ≥1 and at least 3 dimensions are 2.
- L3: all six are 2; 3 unseen features calibrate to at least 2/3 READY/READY_WITH_ASSUMPTIONS; **zero false READY**, all verdicts defensible; no blocking gap. One false READY fails calibration regardless of the 2/3 count.
- L4: L3 + sustained refresh + calibration maintained.

Default target: L3 for the target context. Below L3, A can still run and B can still assess, but B must show context gaps and should not overclaim.

### Granularity

- Score per bounded context / Maven module; never one global monorepo number.
- `docs/sdd/READINESS.md` can be an index with one `## <context>` section per context, or use `docs/sdd/readiness/<context>.md`; each context needs its own six scores and level.
- Global docs: PROJECT, ARCHITECTURE, GLOSSARY, DECISIONS, QUALITY.
- Domain docs: `docs/domain/<context>.md`; small repos may use one `DOMAIN.md`.
- Java: record Build & runtime under Verification/Architecture (wrapper, JDK, DB/containers, build/test/run commands, test limits).

### Report template

```md
---
sdd:
  kind: readiness
  scope: billing
  confidence: mixed
  sources:
    - docs/PROJECT.md
    - docs/domain/billing.md
    - docs/ARCHITECTURE.md
    - docs/QUALITY.md
    - docs/INDEX.md
    - src/main/java/com/acme/billing/**
    - src/test/java/com/acme/billing/**
  verified: 2026-11-28
---

# Project Readiness — billing

Level: L2 (Contextual)

| Dimension | Score | Evidence | Gap |
|---|---|---|---|
| Product | 2 | PROJECT.md | non-goals thin |
| Domain | 2 | domain/billing.md, 12 BRs | 3 BRs lack tests |
| Architecture & technical | 1 | AGENTS map | no container view |
| Verification | 2 | QUALITY.md, `mvnw test` | — |
| Retrieval & freshness | 2 | INDEX.md | 2 anchors need re-check |
| Decision & autonomy | 1 | AGENTS.md | no AUTONOMY.md |

## Calibration
| Feature | Type | Baseline | Verdict | Questions | Notes |
|---|---|---|---|---|---|
| F1 | CRUD+permission | current | READY | 0 | — |
| F2 | rule+boundary | current | READY_WITH_ASSUMPTIONS | 1 | assumption A-003 |
| F3 | integration | current | NOT_READY | — | missing external contract |

Keep verdicts `pending` until B issues them; A must not predict. Record whether the baseline is the current tree or a representative frozen tree.

## Top gaps
1. Add `AUTONOMY.md`.
2. Add tests or "no test" flags for BR-BILLING-004/007/009.
3. Re-verify 2 stale INDEX anchors.

## Residual risks
- Refund policy >30 days is inferred from code; needs human confirmation (Q-004).

## Next action
Run `refresh --scope billing` after resolving Q-004; re-score.
```

## B. Feature readiness (5 dimensions, 0–2)

See `feature-readiness.md` for the full rubric and report template. Summary:

| Dimension | 0 | 1 | 2 |
|---|---|---|---|
| Requirement clarity | missing/contradictory | partial, needs inference | intent, users, outcome, scope, non-goals clear |
| Domain context | no relevant rules | docs only, no code/test evidence | rules/invariants/terms/decisions have anchors |
| Technical context | no boundaries/integration info | partial inference | architecture, integration, data, security, NFRs clear |
| Verification context | no verification path | partial commands/environment | test commands, environment, data, observable results clear |
| Decision completeness | blocking unknown | non-blocking assumptions | no blocking unknown; assumptions explicit |

Statuses:

- `READY`: all 2, no blocking gap, no assumptions.
- `READY_WITH_ASSUMPTIONS`: no blocking gap, non-blocking assumptions listed.
- `NOT_READY`: any 0, blocking gap, or affected context unknown.

## Scoring tips

- Score evidence, not prose volume. A 20-line doc with verified rules beats a 300-line summary.
- Do not award 2 for "document exists"; require anchors and a verification date.
- Verification 2 needs at least one **observed successful run** with command, environment, date, result, and what it did not cover. The run can be a test suite, a smoke command, or a reproducible manual acceptance run; manual steps alone are not a run unless executed and recorded.
- Do not count compile/package-only, skipped tests, zero executed tests, or “context started” as Verification 2. A run that fails on a real environment/prerequisite is evidence of a gap, not a pass.
- If no safe run is possible, Verification is at most 1 and the project caps at L2. Record the missing prerequisite and the command that would unlock it. Local dependency/container downloads are acceptable for the verification run; production data/services are not.
- Record environment traps found while running (locale, timezone, encoding, ports, container prerequisites); they are part of Verification/Architecture context, not noise.
- A-generated docs are not independent evidence. The anchor must be code/tests/ADR, not another doc A just wrote.
- Record what is missing, not just a number.
- Re-score after refresh; compare, do not inflate.
- If the agent cannot verify a dimension, score 0/1 and say why.
- For B, false READY is worse than NOT_READY; when in doubt, list the gap.
- L3 requires calibration with unseen features. If calibration has not run, the level is at most L2 even when the six static dimensions are 2.
- Calibration must exercise the **same context/baseline** (or a frozen base shown to be representative). Passing 3 features on an older tree does not automatically certify the current tree; re-bootstrap or justify representativeness.
- Do not pre-judge unseen calibration features in `READINESS.md`. A may list the calibration set as `pending`; only B may issue feature verdicts. A predicted verdict is a bias, not evidence.
