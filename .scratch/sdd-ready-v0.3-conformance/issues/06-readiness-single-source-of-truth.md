# 06: Readiness documentation single source of truth

**What to build:** The skill, references, templates, and checker agree on one value or rule for UNKNOWNS capacity, AUTONOMY ownership, B's OpenSpec boundary, REQUEST provenance, version references, and ARCHITECTURE/DECISIONS requirements for L3.

**Blocked by:** 03, 04, 05

**Status:** resolved

- [x] UNKNOWNS capacity is one value (30 open / 160 lines) in the template, reference, checker, and changelog.
- [x] AUTONOMY ownership is explicit: A may create one conservative `assumed` default at bootstrap; after human confirmation it is human-owned and A never edits it.
- [x] B's OpenSpec boundary is one rule; contradictory permission to mention OpenSpec as optional is removed.
- [x] REQUEST provenance is consistently optional or mandatory; no template cites a file that no workflow creates.
- [x] All version references say 0.3.0.
- [x] ARCHITECTURE and DECISIONS are either required for L3 or explicitly mergeable, consistently across the artifact specification and checker.
- [x] A consistency test or lint fails on the known contradictory phrases.

## Comments

- Branch: `ticket/06-readiness-single-source-of-truth`; implementation commit `9293d6e` (`docs: align readiness docs and checker on one rule per concept`). Integration tip `7115c4e` was merged before reporting (`Already up to date`, no conflicts).
- Tests: `python -m unittest discover -s tests -v` — 141 tests ran, 140 passed, 1 skipped (`skills-ref`/`agentskills` validator not installed). `python -m compileall -q sdd-ready/scripts` clean. `check --root tests/fixtures/clean` — 0 errors, 0 warnings.
- UNKNOWNS: canonical `references/artifact-spec.md` keeps `≤30 open (160 lines)`; the template comment mirrors it; `constants.UNKNOWNS_OPEN_BUDGET = 30` now drives `checks.py` and the existing `BUDGETS["docs/sdd/UNKNOWNS.md"] = 160`. A round-trip test creates 31 open entries and asserts the public `check` warning says `budget 30`.
- AUTONOMY: `artifact-spec.md` defines bootstrap creation of one `confidence: assumed` policy, human ownership after confirmation, and “never edits confirmed content”; the refresh ownership row and SKILL hard rule mirror it; the template starts `assumed` with an explicit confirmation comment.
- Framework boundary: `feature-readiness.md` owns the single rule (“Never name, require, or recommend OpenSpec or any other SDD framework, even as an optional adapter”); SKILL points to it, the adapter points to it, and the optional-mention loophole was removed. The feature-report template does not name a framework.
- REQUEST: feature text is the input; `REQUEST.md` is documented as optional and is absent from every default `sdd.sources` list.
- Versions: root README and downstream README say `0.3.0`; active docs contain no `v0.2`; `docs/design.md` and `docs/design-final.md` keep their v0.2 history but now carry an explicit “current skill 0.3.0” historical banner.
- L3 contract: `artifact-spec.md` and `readiness.md` state that ARCHITECTURE/DECISIONS **content** is required for L3 while the files are optional and mergeable; the checker keeps them in `OPTIONAL_DOCS` and warns, with a comment that the warning is intentional. The design-final L3 line now includes `false READY = 0`.
- Remaining drift aligned in place: refresh defaults to `UNKNOWNS.md` and asks only blocking/high-impact questions (still ≤5 per run); SKILL distinguishes the hard host budget (≤500 lines / ≤5k tokens) from the internal split trigger (>300 lines / >2.5k tokens); READINESS and FEATURE_READINESS templates use single `<level>`/`<verdict>` placeholders instead of menus the checker rejects.
- Consistency test: `tests/test_docs_consistency.py` (41 tests) scans an explicit active-doc allowlist (`SKILL.md`, skill README, references, templates, root README, downstream README), imports checker constants, includes negative cases for the forbidden-phrase helpers, and excludes historical design docs/changelogs/pilot reports/research and `tests/fixtures/**`; historical design docs are checked only for their version banner. `tests/README.md` documents the new suite.
- Historical docs intentionally not rewritten: `docs/design.md` (historical v0.2 analysis), `docs/design-final.md` (v0.2 design baseline, only banner + L3 line + output/§8 notes were aligned), `docs/skill-changelog-0.3.0.md`, `docs/pilot-cargo-report.md`, `docs/historical-calibration-report.md`, and all fixture menus/values.
- Merge: `48158d8` (`merge: ticket 06 readiness single source of truth`) merged `ticket/06-readiness-single-source-of-truth` into `integration/sdd-ready-v0.3-conformance` with `--no-ff`; no conflicts. Post-merge verification on integration: 141 tests ran, 140 passed, 1 skipped; `compileall` clean; fixture `check` 0 errors, 0 warnings; spot-checks confirmed UNKNOWNS `30 open / 160 lines`, the AUTONOMY bootstrap/human-owned handover, B's single framework rule, both READMEs at `0.3.0`, design-final L3 `false READY = 0`, and no default feature-report source citing `REQUEST.md`.
- One-line summary: each drifted readiness rule now has one canonical statement, mirrored by templates and enforced by an executable consistency contract.
