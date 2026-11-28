# Spec: sdd-ready v0.3 conformance hardening

Status: ready-for-agent
Feature: sdd-ready-v0.3-conformance
Seam: one — helper CLI + fixture repositories
Baseline: design-final (the narrowed A/B readiness scope; current skill version 0.3.0)

## Problem Statement

As the maintainer and a user of `sdd-ready`, I want the skill to load reliably on strict Agent Skills hosts, behave predictably within the design-final A/B scope, and keep its default templates consistent with its validators.

Today I cannot trust it as a finished v0.3 because:

- The skill frontmatter is not valid YAML, so strict hosts may fail to load the skill even though permissive hosts appear to work.
- The design-final requires per-context readiness, but the default report template produces a single global score; the feature report validator is much weaker than the documented report shape.
- Repeated rules across the main skill, references, and templates have already drifted: UNKNOWNS capacity, AUTONOMY ownership, OpenSpec wording, and version references disagree.
- The helper CLI has grown past its own complexity budget and has no unit tests or CI, so changes to templates and validators are hard to trust.
- The default templates assume Java paths, which creates false warnings in small or non-Java repositories.
- The declared design-final validation metrics are only partially measured.

## Solution

Deliver a v0.3 conformance hardening pass without changing the A/B architecture or the design-final scope:

- Make the skill frontmatter valid and validate it in CI.
- Make per-context readiness the default output and make the checker accept both supported layouts.
- Enforce the documented feature readiness report schema, including conditional contract/security gates and code/test provenance.
- Collapse repeated rules to a single source of truth.
- Split or explicitly exempt the helper CLI from its 800-line budget, and add unit tests plus CI.
- Make the core templates language-neutral and move Java-specific globs into the Java adapter.
- Add reference tables of contents and explicit “read when” pointers.
- Measure the remaining design-final validation metrics and test refresh/audit end to end.

Trigger evaluation is deliberately out of scope for this spec; it needs a separate skill-invocation harness.

## User Stories

1. As a skill maintainer, I want valid YAML frontmatter, so strict hosts load the skill instead of silently failing.
2. As a Claude Code user, I want the description to trigger on readiness, bootstrap, and refresh requests, so I do not have to remember the exact skill name.
3. As an OpenCode user, I want the path-derived skill ID and frontmatter name to stay consistent, so the skill is discovered correctly.
4. As a skill author, I want only spec-allowed frontmatter fields, so the skill passes `skills-ref validate`.
5. As a repository maintainer, I want per-context readiness reports, so a monorepo does not receive one misleading global score.
6. As a feature owner, I want the feature report schema to be enforced, so a report cannot pass with an empty score table.
7. As a reviewer, I want the checker to reject menu placeholders, so an unfilled verdict or level cannot be read as a real result.
8. As a reviewer, I want missing contract or security gate rows to fail validation when those gates apply, so incomplete reports are visible.
9. As an A bootstrap agent, I want a clear AUTONOMY ownership rule, so I know whether I may create a conservative default at bootstrap.
10. As a B assessor, I want one rule about mentioning OpenSpec, so I do not violate the framework-agnostic boundary.
11. As a maintainer, I want one UNKNOWNS capacity rule, so the template and checker cannot drift apart.
12. As a maintainer, I want the helper CLI within its own complexity budget, so it remains reviewable.
13. As a contributor, I want unit tests for the checker, so I can change validation logic without fear.
14. As a CI system, I want `skills-ref validate` and fixture checks on every change, so packaging regressions fail early.
15. As a non-Java repository owner, I want language-neutral template defaults, so I do not get false `src/main/**` warnings.
16. As a small-repository owner, I want both `DOMAIN.md` and `docs/domain/*.md` layouts to work, so I can choose the simpler structure.
17. As a skill reader, I want a table of contents in long references, so I can find the relevant section quickly.
18. As a skill reader, I want explicit “read when” pointers, so I load only the reference needed for the current mode.
19. As a release manager, I want all version references to say 0.3.0, so users know what they are running.
20. As a security reviewer, I want downstream PR material outside the installed skill, so the skill remains a readiness gate.
21. As an auditor, I want false-gap rate, time-to-assess, and A-to-B reassessment measured, so design-final section 9 is real.
22. As a maintainer, I want refresh and audit tested end to end, so the skill is not only proven for bootstrap and assess.
23. As a maintainer, I want F1–F4 rerun on the final 0.3.0 skill, so the calibration is not a mix of versions.
24. As a user, I want the skill to keep its no-SDD-artifacts and no-PR boundary, so it stays a readiness gate rather than becoming an SDD framework.
25. As a Claude Code user, I want the description to front-load the readiness, bootstrap, and refresh triggers and state what the skill is not for, so it fires on the right requests.
26. As a maintainer, I want feature reports to have an explicit freshness contract, so a stale report is either detected or clearly point-in-time.
27. As a non-Java repository owner, I want inventory to detect my build and test commands, so the readiness report is useful without Java assumptions.
28. As a CLI user, I want `--help`, `--json`, `--dry-run`, and stderr diagnostics, so I can script the checker and debug failures.

## Implementation Decisions

- **Keep one skill; do not split A/B now.** The current A/B references are sufficiently separate; splitting is a later decision. The script-size trigger must be resolved without using A/B split as a substitute for script structure.
- **Frontmatter and packaging:** use a block scalar or quoted description; keep only spec-allowed fields; keep the version as a string under metadata; run `skills-ref validate` in CI.
- **Description:** rewrite the description in imperative voice, front-load the bootstrap/refresh/assess use cases, and include positive and negative trigger boundaries; keep it under the 1,024-character limit. Trigger evaluation remains a separate spec, but the description rewrite is part of this hardening.
- **Readiness output:** the default template supports either an index of per-context sections or per-context files; the checker accepts both; no global monorepo score is permitted.
- **Feature report schema:** enforce five dimension rows, 0–2 scores, an assumptions table, a gaps table, a scope/non-goal check, applicable contract/security gate rows, and code/test provenance. Reject slash, pipe, and angle-bracket menu placeholders in verdict and level fields. Decide feature-report freshness explicitly: either include feature reports in the manifest with their own freshness mode, or keep them point-in-time and have `check` validate that their code/test sources still exist.
- **Single source of truth:** choose one UNKNOWNS capacity (30 open / 160 lines); define AUTONOMY bootstrap ownership once; make B’s OpenSpec boundary unambiguous; make REQUEST provenance optional or mandatory, not dangling; align all version references; decide whether ARCHITECTURE and DECISIONS are required for L3 or explicitly mergeable.
- **Helper CLI:** preserve `inventory`, `check`, and `manifest` behavior; split into modules if the 800-line budget remains exceeded; preserve `--help`, `--json`, `--dry-run`, non-interactive operation, stderr diagnostics, and meaningful exit codes; add unit tests.
- **Trust boundary:** assert in CI that the helper remains standard-library-only and makes no network calls; document that running a project's own test or smoke command is a separate, explicitly recorded verification action, not part of the helper's guarantees.
- **Templates:** use language-neutral source/test defaults; move Java-specific globs to the Java adapter; support both `DOMAIN.md` and `docs/domain/*.md`; expand anchor checking to common non-Java extensions.
- **Non-Java inventory:** extend command detection beyond package scripts and Make targets to Python, Rust, and Go manifests, and add a non-Java fixture that proves the inventory output is useful without Java assumptions.
- **References:** add tables of contents to references over 100 lines; add explicit “read when” pointers; remove duplicated rules from the main skill body.
- **Packaging boundary:** move downstream PR material out of the installable skill or mark it non-installable; add a license file or field; document the Codex `.agents/skills` install path.
- **Validation:** add false-gap rate, time-to-assess, and A-to-B reassessment to the historical report; run one real refresh and one audit; rerun F1–F4 on the final skill.
- **API contract:** `check` exits non-zero on hard errors and zero on clean or warning-only runs unless `--strict` is set; `--json` returns stable machine-readable errors and warnings; feature report paths and the per-context readiness layout are documented contracts, not conventions left to the agent.

## Testing Decisions

- **Primary seam:** the existing helper CLI plus fixture repositories. Tests assert external behavior only: command output, exit codes, JSON shape, and file effects.
- **What makes a good test:** a test should fail when a user-visible contract breaks, not when an internal function is renamed. Prefer one end-to-end fixture over many mocked unit tests.
- **Modules tested:** inventory language and command detection; check for required docs, per-context readiness, feature reports, links, anchors, sources, secrets, budgets, level, and verdict; manifest freshness and stale/new/removed states; packaging validation.
- **Prior art:** reuse the existing TypeScript, Java, feature-check, and feature-gate fixtures; add a two-context monorepo fixture, a small-repository `DOMAIN.md` fixture, and a non-Java fixture.
- **Skill loading:** `skills-ref validate` is a packaging check; add one OpenCode and one Claude Code load smoke test. This is not a separate code seam.
- **Trigger evaluation:** out of scope for this spec; it requires a separate skill-invocation harness and a no-skill baseline.

## Out of Scope

- Trigger evaluation, no-skill output baseline, cross-model testing, and execution-trace review; these belong in a separate skill-evaluation spec.
- The 1chz second repository, a complete three-feature calibration, and achieving L3.
- OpenSpec end-to-end adapter testing.
- Full non-Java language support beyond template neutrality and anchor coverage.
- PR, implementation, or downstream review workflows; design-final explicitly excludes them.
- Semantic certification of readiness verdicts; `check` remains structural.
- Splitting the skill into separate A and B skills.

## Further Notes

- The design-final document is the acceptance baseline. The earlier end-to-end PR goal is not.
- The YAML frontmatter fix is a release blocker independent of design-final conformance.
- The issue tracker is local markdown; the spec lives under `.scratch/sdd-ready-v0.3-conformance/spec.md` and carries `Status: ready-for-agent`.
- The selected test seam is one: CLI plus fixtures. A separate skill-evaluation spec will own trigger evaluation, the no-skill output baseline, cross-model testing, and execution-trace review.
- The skill remains framework-agnostic: no SDD artifact generation, no implementation, no PR, and no downstream workflow.
