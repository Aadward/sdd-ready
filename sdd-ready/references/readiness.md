# Readiness models

Two different readiness questions. Do not merge them.

## Contents

- [A. Project readiness (6 dimensions, 0-2)](#a-project-readiness-6-dimensions-02)
  - [Levels](#levels)
  - [Context layouts](#context-layouts)
    - [Layout A: one index with per-context H2 sections](#layout-a-one-index-with-per-context-h2-sections)
    - [Layout B: one report per context](#layout-b-one-report-per-context)
  - [Report shape for one context](#report-shape-for-one-context)
  - [Scoring tips](#scoring-tips)
- [B. Feature readiness (5 dimensions, 0-2)](#b-feature-readiness-5-dimensions-02)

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

L3 requires `ARCHITECTURE` and `DECISIONS` content: Architecture & technical and Decision & autonomy must both score 2. The files are optional and may be merged into `AGENTS.md` or a single decisions file; `check` warns when they are absent, and that warning is intentional — it does not invalidate a merged layout.

Default target: L3 for the target context. Below L3, A can still run and B can still assess, but B must show context gaps and should not overclaim.

### Context layouts

Project readiness is scored per bounded context. A multi-context repository must
not publish one global `Level:` line or one global six-dimension score table:
that claims one readiness level for contexts with different evidence.

`check` detects the layout explicitly, in this order:

1. **Split** — `docs/sdd/readiness/*.md` exists. `docs/sdd/READINESS.md` is an
   index (`kind: readiness-index`) and every context file is a complete report
   (`kind: readiness`). Split layout wins if both layouts are present; mixing
   split files with per-context index sections is an error.
2. **Index sections** — `docs/sdd/READINESS.md` declares a non-empty
   `sdd.contexts` list. Each context is an H2 section named after its context id.
3. **Single (legacy)** — anything else. Existing single-context reports keep
   their warning-only `Level:` check. A one-context index (`contexts: [billing]`)
   is still layout A; use the legacy report only when no contexts are declared.

Layout contract:

| Rule | Requirement |
|---|---|
| Context id | Slug: `[A-Za-z0-9._-]+`. Matching is case-insensitive; duplicates that differ only by case are errors. |
| Split file | `docs/sdd/readiness/<context>.md`; `sdd.scope` equals the file stem; the stem appears in the index `sdd.contexts`. |
| Index list | Every split file is listed in `sdd.contexts`, and every declared context has a split file. Missing or extra files are errors. |
| Index kind | `readiness-index` for the split index only. A context report uses `readiness`. |
| Per-context level | Exactly one `Level:` line, value `L0`–`L4` with an optional label. Menus such as `L2/L3` are errors. |
| Per-context scores | One table with the six dimensions, score cells exactly `0`, `1`, or `2`, and non-empty evidence and gap cells. |
| Per-context calibration | A calibration table with Feature and Verdict headers. L3 also needs three calibration rows and a `false READY` gate line inside that context. |
| Per-context gaps | A non-empty blocking-gaps list. `- None.` is valid. |
| No global score | The index may have a context/level/report table, but no `Level:` line and no six-dimension score table. |
| Budget | 100 lines per context, not per file. Layout A measures each H2 section body; layout B measures each context file. |

#### Layout A: one index with per-context H2 sections

```md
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
| F1 | CRUD + permission | current | pending |
| F2 | rule + boundary | current | pending |
| F3 | cross-module/integration | current | pending |

### Blocking gaps

- None.

## payments

Repeat the block above with an independent level, six scores, calibration, and
gap list. Do not add a global level or a shared score table.
```

#### Layout B: one report per context

`docs/sdd/READINESS.md` is an index only:

```md
---
sdd:
  kind: readiness-index
  scope: monorepo
  contexts: [billing, payments]
  confidence: mixed
  sources:
    - docs/PROJECT.md
    - docs/sdd/readiness/billing.md
    - docs/sdd/readiness/payments.md
  verified: 2026-11-28
---

# Project Readiness — index

| Context | Level | Report |
|---|---|---|
| billing | L2 | `docs/sdd/readiness/billing.md` |
| payments | L1 | `docs/sdd/readiness/payments.md` |
```

`docs/sdd/readiness/billing.md` is a complete context report: `kind: readiness`,
`scope: billing`, no `contexts`, then `## Scores`, `## Calibration`,
`## Blocking gaps`, and an optional `## Gate`. The block below uses H3 headings
because it is shown inside Layout A; change them to H2 in a split file.

### Report shape for one context

```md
Level: L2 (Contextual)

### Scores

| Dimension | Score (0–2) | Evidence | Gap |
|---|---|---|---|
| Product | 2 | PROJECT.md | non-goals thin |
| Domain | 2 | domain/billing.md, 12 BRs | 3 BRs lack tests |
| Architecture & technical | 1 | AGENTS map | no container view |
| Verification | 2 | QUALITY.md, documented test command | — |
| Retrieval & freshness | 2 | INDEX.md | 2 anchors need re-check |
| Decision & autonomy | 1 | AGENTS.md | no AUTONOMY.md |

### Calibration

| Feature | Type | Baseline | Verdict |
|---|---|---|---|
| F1 | CRUD+permission | current | READY |
| F2 | rule+boundary | current | READY_WITH_ASSUMPTIONS |
| F3 | integration | current | NOT_READY |

Keep verdicts `pending` until B issues them; A must not predict. Record whether
the baseline is the current tree or a representative frozen tree.

### Blocking gaps

- Add `AUTONOMY.md`.
- Add tests or "no test" flags for BR-BILLING-004/007/009.

### Residual risks

- Refund policy >30 days is inferred from code; needs human confirmation (Q-004).

### Next action

Run `refresh --scope billing` after resolving Q-004; re-score.
```

### Scoring tips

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
