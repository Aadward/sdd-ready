---
sdd:
  kind: readiness
  scope: <scope>
  confidence: mixed
  sources:
    - docs/PROJECT.md
    - docs/domain/**
    - docs/ARCHITECTURE.md
    - docs/GLOSSARY.md
    - docs/DECISIONS.md
    - docs/QUALITY.md
    - docs/INDEX.md
    - src/main/**
    - src/test/**
  verified: <YYYY-MM-DD>
  baseline: <git-commit>
---

# Project Readiness — <scope>

Level: <L0|L1|L2|L3|L4>

## Scores

| Dimension | Score (0–2) | Evidence | Gap |
|---|---|---|---|
| Product |  |  |  |
| Domain |  |  |  |
| Architecture & technical |  |  |  |
| Verification |  |  |  |
| Retrieval & freshness |  |  |  |
| Decision & autonomy |  |  |  |

## Calibration

| Feature | Type | Baseline | Verdict | Questions | Notes |
|---|---|---|---|---|---|
| F1 | CRUD + permission |  | pending |  |  |
| F2 | rule + boundary |  | pending |  |  |
| F3 | cross-module/integration |  | pending |  |  |

Keep verdicts `pending` until B issues them; A must not predict. Record whether the baseline is the current tree or a representative frozen tree.

## Blocking gaps

- 

## Top next actions

1. 
2. 
3. 

## Residual risks

- 

## Gate

- [ ] 6 dimensions ≥ 2
- [ ] 3-feature calibration: at least 2/3 READY/READY_WITH_ASSUMPTIONS with **0 false READY**
- [ ] No blocking unknown
- [ ] `check` has no hard errors
- [ ] `AGENTS.md` has read order, boundaries, context/readiness handoff
- [ ] `AUTONOMY.md` has hard stops and defaults
