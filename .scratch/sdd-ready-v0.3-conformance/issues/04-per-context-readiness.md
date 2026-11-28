# 04: Per-context readiness contract

**What to build:** A multi-context repository can produce per-context readiness scores without a misleading global score. The default readiness output supports both an index of per-context sections and per-context files, and the checker accepts both layouts.

**Blocked by:** 02

**Status:** resolved

- [ ] The default readiness template documents both supported layouts: one index with per-context sections, or one file per context.
- [ ] `check` accepts both layouts and rejects a single global score for a multi-context fixture.
- [ ] A two-context fixture produces two independent levels, score tables, and gap lists.
- [ ] Existing single-context fixtures still pass unchanged.
- [ ] The per-context contract is documented in the readiness reference.

## Comments

- Merge: `884b568` (`merge: ticket 04 per-context readiness contract`, `--no-ff`, no conflicts). Implementation commits on `ticket/04-per-context-readiness`: `27a8050`, `82f78cf`.
- Tests: `python -m unittest discover -s tests -v` — 88 tests ran, 87 passed, 1 skipped (`skills-ref`/`agentskills` validator not installed).
- Fixtures: `readiness-multi-index` and `readiness-split` exit 0 with 0 errors/0 warnings; `readiness-multi-global-score` exits 1 with 4 errors (global Level, global score table, no H2 for `billing`/`payments`); `readiness-multi-missing-context` exits 1 (`payments` missing `### Scores`); `readiness-split-unindexed` exits 1 (`payments` not in `sdd.contexts`); existing `clean` fixture still exits 0.
- One-line summary: multi-context readiness now supports indexed per-context sections and split per-context files, rejects a global score, and leaves single-context behavior unchanged.
