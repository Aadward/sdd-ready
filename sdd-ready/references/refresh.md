# Incremental refresh

Refresh updates the project context layer. It does not generate SDD artifacts, implement code, or create PRs. B's readiness reports are inputs the user may act on; A does not parse them automatically.

## Contents

- [Triggers](#triggers)
- [Scope and focus](#scope-and-focus)
- [1. Detect changes](#1-detect-changes)
- [2. Map to documents](#2-map-to-documents)
- [3. Refresh only affected sections](#3-refresh-only-affected-sections)
- [4. Ownership](#4-ownership)
- [5. Checks](#5-checks)
- [6. Idempotency](#6-idempotency)
- [7. No-op](#7-no-op)
- [Refresh log format](#refresh-log-format)

## Triggers

- After a merge (default).
- Before a cross-domain feature.
- After changes to domain model, API, schema, permissions, pricing, build/runtime, or CI.
- Periodic audit (weekly/monthly).
- Optional CI check when docs or evidence change.

Do not run on every commit; tie refresh to semantic changes.

## Scope and focus

The user may pass:

```bash
sdd-ready refresh --scope billing
sdd-ready refresh --focus docs/domain/billing.md#refunds
```

- `--scope`: bounded context / Maven module.
- `--focus`: a specific doc/section, often copied from B's `suggested_next_action`.
- There is no `--from-readiness` mode; A does not need to understand B's report format.

## 1. Detect changes

Prefer git:

```bash
git diff --name-only <last-verified-commit>..HEAD
git status --porcelain
```

Store the last verified commit in `docs/sdd/STATE.md` or `docs/sdd/manifest.json`.

Without git, use the manifest: hash every file matched by each doc's `sdd.sources`, compare with stored hashes.

## 2. Map to documents

Each doc declares:

```yaml
sdd:
  sources:
    - src/main/java/com/acme/billing/**
    - src/test/java/com/acme/billing/**
```

Changed file → matching source pattern → affected doc. Also check:

- `INDEX.md` anchors (files/symbols still exist).
- `GLOSSARY.md` terms (renamed/deleted).
- `DOMAIN.md` rules (tests changed).
- `QUALITY.md` commands/CI/runtime prerequisites.
- `DECISIONS.md` conflicts with new code.

If a changed file maps to no doc, ask: is this a new capability/domain? If yes, create a scoped doc or add it to `UNKNOWNS.md`; do not silently ignore it.

## 3. Refresh only affected sections

- Re-read the changed code/tests and the doc section.
- Update facts, anchors, confidence, and `verified` date.
- Preserve human prose, ADRs, question answers, and `AUTONOMY.md`.
- New ambiguity → `UNKNOWNS.md`.
- Do not rewrite the whole document; use targeted edits.
- If the change invalidates a rule, mark it `deprecated` and link the replacement.
- If code and docs conflict, record the conflict; do not silently choose.

## 4. Ownership

| Content | Owner | Refresh behavior |
|---|---|---|
| PROJECT/DOMAIN/ARCHITECTURE/GLOSSARY/INDEX/QUALITY | A | Update with evidence; preserve human additions |
| DECISIONS entries | Human + A | Human decisions win; A may propose/append |
| UNKNOWNS answers | Human | Never overwrite; convert to decision |
| AUTONOMY | A creates the initial assumed policy; human after confirmation | A never edits confirmed content; refresh proposes only |
| AGENTS.md | A | Update its content; preserve human additions |
| Human-written sections | Human | Read-only; record conflicts |
| B readiness reports | B | Never edit during A refresh |

## 5. Checks

Run `scripts/sdd_ready.py check` if available; otherwise verify:

- Relative links resolve.
- Code anchors exist; symbols exist when feasible (best-effort).
- Every `sdd.sources` glob still matches files.
- Budgets respected.
- No blocking unknowns.
- No secrets/tokens.
- Required headings present.
- No `TODO`/`TBD` in factual content.
- Stale docs are reported with the changed source.

Hard errors: broken links, missing evidence, secrets. Warnings: stale sources, budget overruns, missing optional sections.

## 6. Idempotency

- Compare before writing; no change → no diff.
- Stable IDs; managed blocks; no duplicate append.
- Save progress in `docs/sdd/STATE.md`; support `--resume`.
- Append only a short summary to `docs/sdd/refresh-log.md`.
- Serialize per scope; use a lock file or separate files if concurrent.

## 7. No-op

If no evidence changed and checks pass:

```text
No update. Last verified: 2026-11-28. Sources unchanged.
```

Do not manufacture edits, reorder sections, or rewrite for style.

## Refresh log format

```md
## 2026-11-28 — post-merge `add-refund-policy`
- Changed sources: `src/main/java/com/acme/billing/RefundPolicy.java`
- Updated: `docs/domain/billing.md#refunds`, `docs/INDEX.md#refunds`
- New questions: Q-004
- Resolved: Q-002 (ADR-012)
- Checks: links ok, anchors ok, 0 hard errors
```
