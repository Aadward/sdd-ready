# Workflow details

`sdd-ready` has two capabilities: **A. Project readiness** and **B. Feature readiness**. Use this file for phase checklists and stop conditions; keep `SKILL.md` as the entry point.

## Contents

- [A. Bootstrap](#a-bootstrap)
  - [Phase 0 — Detect and scope](#phase-0-detect-and-scope)
  - [Phase 1 — Inventory](#phase-1-inventory)
  - [Phase 2 — Harvest evidence](#phase-2-harvest-evidence)
  - [Phase 3 — Draft before asking](#phase-3-draft-before-asking)
  - [Phase 4 — Ask only residual gaps](#phase-4-ask-only-residual-gaps)
  - [Phase 5 — Write and merge](#phase-5-write-and-merge)
  - [Phase 6 — Validate and hand off](#phase-6-validate-and-hand-off)
- [A. Refresh](#a-refresh)
- [A. Audit](#a-audit)
- [B. Assess](#b-assess)
- [Stop conditions](#stop-conditions)

## A. Bootstrap

### Phase 0 — Detect and scope

- Repo root, git status, languages, build wrappers, modules, CI, test commands.
- Existing docs: README, `docs/`, ADRs, OpenAPI/GraphQL/protobuf, schema docs, runbooks.
- Existing SDD tooling: `openspec/config.yaml` (2.x), `openspec/project.md` (1.x). Optional; do not require it.
- Choose one scope: repo root, package, Maven module, or bounded context.
- Output: a short scope statement and a file-read budget.

Stop if the repo is generated/vendored or has no product intent; say so instead of inventing context.

### Phase 1 — Inventory

- Run `scripts/sdd_ready.py inventory` if available.
- Read package/build manifests, CI, test config, entry points, modules, top-level dirs.
- For Java: detect `pom.xml`/`build.gradle*`, `mvnw`/`gradlew`, JDK, Spring/Jakarta hints, DB/Testcontainers, test commands. See `java.md`.
- Skip `node_modules`, `vendor`, build output, generated code, binaries, lockfiles.
- Output: languages, commands, test dirs, CI, entry candidates, existing docs.

### Phase 2 — Harvest evidence

Read in this order, keeping anchors:

1. **Product**: README, docs, package metadata, UI/i18n copy, pricing/plan config, feature flags, analytics events.
2. **Domain**: schemas/migrations, validators, enums, error codes, permissions/roles, state machines, seed/fixtures, API specs, tests.
3. **Architecture**: entry points, service boundaries, config/env, queues/jobs, external SDKs, infra/CI, ADRs, observability.
4. **Quality**: test layout, CI gates, coverage config, fixtures, flaky markers, runtime prerequisites.
5. **Decisions**: ADRs, changelog, commit messages that explain why, PR descriptions.
6. **Vocabulary**: identifiers, UI strings, API names, test names, docs.

Rules:

- Every non-obvious claim gets an anchor.
- Code/tests are current behavior; docs are intent. If they conflict, record it.
- No network, no unknown scripts.
- Stop when evidence saturates (new files add no new terms/rules/boundaries) or the budget is exhausted.

**Parallel analysis (if subagents are available):** split the read-only work into domain, architecture, quality, and product/index slices. Each subagent writes an evidence note with `path#symbol` anchors to a staging directory; the main agent synthesizes the docs. Do not let one agent both invent and approve claims. Do not give subagents the feature issue/PR when preparing calibration.

**Independence:** A-generated docs are not independent evidence. A readiness score must point to code/tests/ADRs, not merely to another doc A just wrote. Use a fresh auditor to sample claims before declaring L3.

### Phase 3 — Draft before asking

- Copy only templates with real content from `assets/templates/`.
- Keep budgets; split by domain instead of growing one file.
- Put unresolved items in `UNKNOWNS.md`, not in facts.
- Add `sdd` frontmatter with `sources` and `verified`.
- Build `INDEX.md` from capability → entry → rules → tests → docs.
- For Java, record Build & runtime under Verification/Architecture: wrapper, JDK, DB/containers, build/test/run commands, known limits.

### Phase 4 — Ask only residual gaps

- Classify each unknown: inferable / conventional / assumable / must ask / human-only.
- Ask at most 5 must-ask questions, ranked by impact × blocking. Refresh defaults to writing non-blocking gaps to `UNKNOWNS.md`; only blocking/high-impact questions interrupt.
- Each question: what was searched, why evidence is insufficient, options, recommendation, default, impact, reversibility.
- If no structured question tool, write to `UNKNOWNS.md` and continue with defaults.
- Stop before guessing on irreversible/security items.

### Phase 5 — Write and merge

- Use managed blocks for shared files.
- Preserve human decisions, answers, and prose.
- For OpenSpec 2.x: `AGENTS.md` is yours; prefer `config.yaml` `context`/`rules`/`operations`; don't fork schema by default.
- For OpenSpec 1.x: use managed blocks; don't clobber its `AGENTS.md` hand-off.

### Phase 6 — Validate and hand off

- Run `scripts/sdd_ready.py check --allow-missing` during bootstrap; without `--allow-missing` before declaring ready.
- Run `scripts/sdd_ready.py manifest --write` if the repo will use incremental refresh.
- Record the actual validation results in `STATE.md` (`check` errors/warnings, manifest fresh/stale, build/test/smoke command + result or `UNVERIFIED`). Do not leave “see below” placeholders with no below.
- A run may be a test suite, smoke command, or executed manual acceptance path; compile/package-only, skipped/zero-test, and context-start-only runs do not count. If no safe run is possible, cap Verification at 1 and L2.
- Write `READINESS.md` with 6 scores, level, context gaps, residual risks.
- Summarize: docs created, evidence coverage, open questions, next action.

## A. Refresh

1. **Detect**: `git diff` since last verified commit, or manifest hash comparison.
2. **Map**: changed file → docs via `sdd.sources`; check anchors/terms/tests/CI.
3. **Update**: only affected sections; preserve human content; new gaps → `UNKNOWNS.md`.
4. **Verify**: links, anchors, budgets, secrets, blocking unknowns, stale evidence.
5. **Log**: append a short `refresh-log.md` entry; no-op if nothing changed.
6. **Re-score**: update `READINESS.md`.

Triggers: after a merge, before a cross-domain feature, or after domain/API/schema/permission changes. Do not run on every commit.

The user may pass a `--scope` or `--focus` copied from B's `suggested_next_action`; A does not need to parse B's report. There is no automatic `--from-readiness` mode.

## A. Audit

- Run `check` (and `manifest` dry run).
- Sample 5–10 claims across docs; verify anchors.
- Score readiness dimensions.
- List top gaps and highest-impact questions.
- Do not edit unless asked.

## B. Assess

1. **Input** — feature/requirement only; an existing spec is treated as an expression of the requirement.
2. **Route contexts** — feature keywords + `INDEX`/`GLOSSARY`/domain docs; if ambiguous, list candidates and return `NOT_READY`.
3. **Score 5 dimensions 0–2** — see `feature-readiness.md`.
4. **Verdict** — `READY` / `READY_WITH_ASSUMPTIONS` / `NOT_READY`.
5. **Gaps** — missing item, why needed, target A doc/section, blocking?, suggested question/source.
6. **Report** — `docs/sdd/features/<feature-id>/READINESS.md`; include `suggested_next_action`.
7. **Stop** — non-interactive; no project doc writes; no A trigger.

## Stop conditions

- Blocking unknown with no safe default.
- Check hard errors (secrets, broken evidence, missing required docs).
- Irreversible/high-risk change without human confirmation.
- Evidence budget exhausted; report gaps instead of guessing.
- No changes detected; report no-op.
- B cannot determine affected contexts; report `NOT_READY` with candidates.
- Two A→B rounds without reaching READY; report remaining gaps.
