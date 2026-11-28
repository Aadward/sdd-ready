---
sdd:
  kind: readiness
  scope: <scope>
  contexts:
    - <context>
  confidence: mixed
  sources:
    - docs/PROJECT.md
    - docs/domain/<context>.md
    - docs/ARCHITECTURE.md
    - docs/GLOSSARY.md
    - docs/DECISIONS.md
    - docs/QUALITY.md
    - docs/INDEX.md
    - src/**
    - tests/**
  verified: <YYYY-MM-DD>
  baseline: <git-commit>
---

# Project Readiness — <scope>

Score each bounded context independently. Do not add a global `Level:` line or
a global six-dimension score table: one score cannot represent contexts with
different evidence.

## <context>

Level: <level>

Choose one of L0, L1, L2, L3, or L4; a menu such as `L2/L3` is invalid.

### Scores

| Dimension | Score (0–2) | Evidence | Gap |
|---|---|---|---|
| Product |  |  |  |
| Domain |  |  |  |
| Architecture & technical |  |  |  |
| Verification |  |  |  |
| Retrieval & freshness |  |  |  |
| Decision & autonomy |  |  |  |

### Calibration

| Feature | Type | Baseline | Verdict | Questions | Notes |
|---|---|---|---|---|---|
| F1 | CRUD + permission |  | pending |  |  |
| F2 | rule + boundary |  | pending |  |  |
| F3 | cross-module/integration |  | pending |  |  |

Keep verdicts `pending` until B issues them; A must not predict. Record whether
the baseline is the current tree or a representative frozen tree.

### Blocking gaps

- 

### Top next actions

1. 
2. 
3. 

### Residual risks

- 

### Gate

- [ ] 6 dimensions ≥ 2
- [ ] 3-feature calibration: at least 2/3 READY/READY_WITH_ASSUMPTIONS with **0 false READY**
- [ ] No blocking unknown
- [ ] `check` has no hard errors
- [ ] `AGENTS.md` has read order, boundaries, context/readiness handoff
- [ ] `AUTONOMY.md` has hard stops and defaults

When another context exists, repeat from `## <context>` with its own level,
score table, calibration, blocking gaps, and gate.

## Layout B — one report per context

Use layout A above (one index with per-context H2 sections) or layout B below
(one index plus one file per context). Do not mix the two.

For layout B, make `docs/sdd/READINESS.md` an index and move each scored block
into `docs/sdd/readiness/<context>.md`, changing `###` headings to `##`.

```md
---
sdd:
  kind: readiness-index
  scope: <scope>
  contexts: [<context>, <other-context>]
  confidence: mixed
  sources:
    - docs/PROJECT.md
    - docs/sdd/readiness/<context>.md
    - docs/sdd/readiness/<other-context>.md
  verified: <YYYY-MM-DD>
---

# Project Readiness — index

| Context | Level | Report |
|---|---|---|
| <context> | <level> | `docs/sdd/readiness/<context>.md` |
| <other-context> | <level> | `docs/sdd/readiness/<other-context>.md` |
```

Each `docs/sdd/readiness/<context>.md` has `kind: readiness`, `scope:
<context>`, and its own `## Scores`, `## Calibration`, `## Blocking gaps`, and
optional `## Gate`. The index must list every split file in `sdd.contexts`.
Split files win when both layouts are present; the index must not keep a global
`Level:` or score table.
