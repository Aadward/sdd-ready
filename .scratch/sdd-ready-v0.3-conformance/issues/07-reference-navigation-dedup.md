# 07: Reference navigation + dedup

**What to build:** Long references are navigable, the main skill tells the agent when to read each reference, and duplicated rules live in one authoritative place instead of being restated across the skill body and references.

**Blocked by:** 03, 06

**Status:** resolved

- [x] Every reference longer than 100 lines has a table of contents.
- [x] The main skill lists an explicit “read when” condition for each reference.
- [x] Dimension definitions, question protocol, and hard rules have one authoritative source; the main skill links instead of restating them.
- [x] A documentation lint or test fails when a required TOC or “read when” pointer is missing.
- [x] The main skill stays within its 500-line / 5k-token budget.

## Comments

- Branch: `ticket/07-reference-navigation-dedup`; implementation commit `f2474ec` (`docs: make references navigable and dedup the skill body`). Integration tip `460fd47` was merged before reporting (`Already up to date`, no conflicts).
- TOCs: `## Contents` added to all seven references over 100 lines: `feature-readiness.md`, `readiness.md`, `artifact-spec.md`, `refresh.md`, `workflow.md`, `question-protocol.md`, `java.md`. `openspec-adapter.md` (78 lines) has no TOC. Each TOC covers every H2 (plus selected H3/H4 entries) and all links resolve with the fence-aware slug helper. `java.md` changes are limited to its TOC so ticket 08 can edit the adapter body.
- Read-when pointers: `SKILL.md` `## References` now has one bullet per reference (8), each with a `Read when:` condition and an `A`/`B`/`A+B`/`A only` tag. The condition says when to load the file, not just what it contains.
- Dedup: the main skill no longer restates the A/B phase steps, the five-dimension rubric rows, the full question template/budget detail, the contract inventory and remote-auth decision tables, or the calibration protocol. It keeps the entry decision, stop conditions, hard rules, and safety one-liners (`No SDD artifacts`, `No implementation / PR / review packet`, `confirmed AUTONOMY`, `zero false READY`, `B never names, requires, or recommends`, blocking gates) with links to the authoritative references.
- SKILL measurement: 134 lines, 1,099 words, 8,798 characters, 2,200 estimated tokens (`ceil(characters / 4)`, a documented stdlib-only approximation; target <=2.2k and split trigger <=300 lines / <=2.5k tokens). Host hard cap remains <=500 lines / <=5k tokens.
- Doc lint: `tests/test_doc_navigation.py` uses an explicit reference allowlist, a fence-aware heading parser, TOC coverage/resolution checks, one tagged read-when pointer per reference, negative cases that prove the TOC and read-when lints can fail, the split-trigger/target budget checks, and reviewed phrases that must not return to `SKILL.md`. `tests/README.md` documents the new suite. No templates, checker semantics, feature-report, or per-context readiness contracts were changed.
- Verification: `python -m unittest discover -s tests -v` ran 151 tests, 150 passed, 1 skipped (`skills-ref`/`agentskills` not installed); `python -m compileall -q sdd-ready/scripts` clean; `python sdd-ready/scripts/sdd_ready.py check --root tests/fixtures/clean` returned 0 errors, 0 warnings; a local link/anchor check across `SKILL.md` and all references returned OK.
- Merge: `ticket/07-reference-navigation-dedup` merged into `integration/sdd-ready-v0.3-conformance` as merge commit `b8f23b944b1e1387aeebbe6f8d43eb77d718e624` (`merge: ticket 07 reference navigation and dedup`); branch base was integration `460fd47`, no conflicts.
- Post-merge verification: `python -m unittest discover -s tests -v` ran 151 tests, 150 passed, 1 skipped (`skills-ref`/`agentskills` not installed); `python -m compileall -q sdd-ready/scripts` clean; `python sdd-ready/scripts/sdd_ready.py check --root tests/fixtures/clean` returned 0 errors, 0 warnings; navigation audit confirms 7/7 references over 100 lines have resolving TOCs, all 8 references have exactly one tagged `Read when:` pointer, and `SKILL.md` is 134 lines / 2,200 estimated tokens (`ceil(chars/4)`).
- Summary: references are navigable, `SKILL.md` states when to read each reference, duplicated rules have one authoritative home, and `tests/test_doc_navigation.py` enforces the contract.
