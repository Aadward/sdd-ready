# 05: Feature report contract

**What to build:** A feature readiness report cannot pass with empty scores, missing assumptions or gaps, missing applicable contract/security gate rows, or missing code/test provenance. Feature-report freshness is an explicit contract rather than an implicit omission.

**Blocked by:** 02, 04

**Status:** resolved

- [x] `check` enforces five dimension rows, 0–2 scores, an assumptions table, a gaps table, and a scope/non-goal check for every feature report.
- [x] Applicable contract and security gate rows are required; a report that invokes a gate but omits its decisions fails.
- [x] Feature reports must cite code/test sources, and unresolved or zero-match source patterns are rejected.
- [x] Verdict and level menu placeholders containing `/`, `|`, or angle brackets are rejected.
- [x] Feature-report freshness is either included in the manifest with its own mode, or explicitly point-in-time with source-existence checks; the chosen behavior is documented and tested.
- [x] Bad and good fixtures prove failure and pass, and existing valid reports still pass.

## Comments

- Branch: `ticket/05-feature-report-contract`; implementation commit `6b31dbb` (`feat: enforce feature report contract and point-in-time provenance`). Integration tip `7f209a2` was merged before reporting (`Already up to date`, no conflicts).
- Tests: `python -m unittest discover -s tests -v` — 100 tests ran, 99 passed, 1 skipped (`skills-ref`/`agentskills` validator not installed). `python -m compileall -q sdd-ready/scripts` clean.
- Fixtures: `feature-report-gated` exits 0 with 0 errors/0 warnings (both gates filled, reordered columns parsed by header). `feature-report-bad-schema` exits 1 with 17 errors (menu verdict, missing/duplicate/extra score rows, scores outside 0–2, missing sections, missing header lines, empty/placeholder cells, bad table headers). `feature-report-bad-gates` exits 1 with 4 errors (missing contract row, empty contract Status, missing security row, empty security Evidence). `feature-report-bad-provenance` exits 1 with 5 errors (zero-match, docs-only, unresolved placeholder, missing sources, and Verification=2 without a test source). The existing `feature-report` invalid report now exits 1; its valid report still passes.
- Code-review fix: Verification=2 without a cited test source is now a hard error rather than a warning, matching the checked "code/test sources" contract. `feature-report-optional-sources` proves that merged `docs/ARCHITECTURE.md` / `docs/DECISIONS.md` may zero-match while a non-optional missing source still fails.
- Freshness: feature reports remain point-in-time and stay out of `docs/sdd/manifest.json`. `check` re-expands every `sdd.sources` pattern and reports a missing-source error for deleted/moved roots; a content change still resolves and produces no stale/refresh warning. `Assessed at` is required.
- Template: removed the dangling `docs/sdd/features/<id>/REQUEST.md` source from `FEATURE_READINESS.md` and the reference template; documented the enforced schema and point-in-time contract in `references/feature-readiness.md`.
- One-line summary: feature readiness reports now hard-fail on verdict/score/table/gate/provenance violations and have an explicit point-in-time freshness contract.
- Integration: merged `ticket/05-feature-report-contract` into `integration/sdd-ready-v0.3-conformance` as merge commit `9781b92a17c866345b1955deb2a2128065303474` with no conflicts. Full harness on the integration branch: 100 tests ran, 99 passed, 1 skipped (`skills-ref`/`agentskills` validator absent). Re-verified the fixture contract (`gated` 0/0; `bad-schema` 17 errors; `bad-gates` 4 errors; existing `feature-report` invalid report fails and valid report passes), manifest exclusion of `docs/sdd/features/`, changed-source silence, and deleted-source missing-source errors. One-line summary: `check` now enforces the feature readiness schema, gates, and provenance as a point-in-time contract.
