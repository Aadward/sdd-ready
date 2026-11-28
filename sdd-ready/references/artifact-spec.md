# Project context artifacts

A. Project readiness writes these documents. B. Feature readiness only reads them and writes its own report; it does not create SDD artifacts.

Every document must answer a question that code and tests cannot answer quickly. If an agent can answer it in under a minute by reading code, do not write it.

## Contents

- [Document set](#document-set)
- [Evidence and confidence](#evidence-and-confidence)
- [IDs](#ids)
- [Frontmatter and freshness](#frontmatter-and-freshness)
- [Document rules](#document-rules)
  - [AGENTS.md](#agentsmd)
  - [PROJECT.md](#projectmd)
  - [DOMAIN.md and domain/context.md](#domainmd-and-domaincontextmd)
  - [ARCHITECTURE.md](#architecturemd)
  - [GLOSSARY.md](#glossarymd)
  - [DECISIONS.md](#decisionsmd)
  - [QUALITY.md](#qualitymd)
  - [INDEX.md](#indexmd)
  - [UNKNOWNS.md](#unknownsmd)
  - [AUTONOMY.md](#autonomymd)
  - [READINESS.md](#readinessmd)
- [Anti-patterns](#anti-patterns)

## Document set

| Document | Question it answers | Must contain | Must not contain | Budget |
|---|---|---|---|---|
| `AGENTS.md` | How do I work in this repo? | commands, repo map, read order, hard boundaries, context rules, feature-readiness handoff | domain detail, SDD artifacts | ≤ 150 lines |
| `docs/PROJECT.md` | Why does this exist, for whom, and what is out of scope? | problem, users/roles, goals, non-goals, constraints, success metrics, external systems | implementation detail, endpoint lists | ≤ 150 lines |
| `docs/DOMAIN.md` or `docs/domain/<context>.md` | Which rules must always hold? | bounded context, entities/lifecycles, invariants, `BR-*` rules, edge cases, role differences | schemas, field lists, function walkthroughs | ≤ 300 lines per context |
| `docs/ARCHITECTURE.md` | How is the system shaped and where are the boundaries? | C4 context/containers, key flows, boundaries, NFRs, failure modes, build/runtime | class diagrams, function call graphs | ≤ 250 lines |
| `docs/GLOSSARY.md` | What does this word mean here? | term, definition, aliases, counterexamples, code anchors, status | tutorials, long domain prose | ≤ 200 lines |
| `docs/DECISIONS.md` | Why is it this way? | ADR index + records (context, decision, consequences, alternatives, status) | commit-message dumps | 1 page per ADR |
| `docs/QUALITY.md` | How do we know it works? | test layers, commands, CI gates, `BR-* → test` map, runtime prerequisites, risk areas | test code, unexplained coverage numbers | ≤ 150 lines |
| `docs/INDEX.md` | Where do I start for capability X? | capability → entry → rules → tests → docs, read recipes, keywords, verified anchors | file inventory, per-file summaries | ≤ 200 lines |
| `docs/sdd/UNKNOWNS.md` | What do we not know? | question, impact, reversibility, options, recommendation, default, status, owner | resolved essays | ≤ 30 open (160 lines); archive resolved entries |
| `docs/sdd/AUTONOMY.md` | What may A infer vs ask? | inference rules, hard stops, defaults, question budget | product rules | ≤ 100 lines |
| `docs/sdd/READINESS.md` | Is this project/context ready? | level, 6 scores, evidence, gaps, residual risks; one section/file per context | marketing language | ≤ 100 lines per context |
| `docs/sdd/SOURCES.md` | Which existing docs are authoritative? | topic → source → owner → last verified → status | copies of the sources | ≤ 100 lines |
| `docs/sdd/STATE.md` | Where did bootstrap/refresh stop? | phase, scope, files read, pending areas | narrative logs | ≤ 100 lines |

This is a menu, not a mandate. Small repos may merge `ARCHITECTURE` into `AGENTS.md` and `DECISIONS` into one file. Do not create empty documents.

For L3, the **content** of `ARCHITECTURE` and `DECISIONS` is required: Architecture & technical and Decision & autonomy must both score 2. The files are optional and may be merged into `AGENTS.md` or a single decisions file; `check` warns when they are absent, and that warning does not invalidate a merged layout.

## Evidence and confidence

Every non-obvious claim gets an anchor or a confidence label.

**Anchors**

- Code: `path/to/file.java#symbol` or `#Class.method`.
- Test: `tests/path/FooTest.java#testName`.
- Use full repo-relative or package-relative paths. Ellipses (`src/.../Foo.java`) and bare filenames are ambiguous; the checker only warns for path-like anchors, so a bare filename may pass silently without being verified.
- Config: `config/path`.
- Doc: relative link.
- Human decision: `ADR-###`.
- Runtime: command + short result summary.

**Confidence**

| Label | Meaning | How to treat it |
|---|---|---|
| `verified` | Code/test/ADR/runtime directly proves it | Trust, but re-check anchors if stale |
| `inferred` | Multiple consistent signals, not directly confirmed | Verify before high-impact use |
| `assumed` | Chosen to proceed; not confirmed | Surface in readiness report; validate |
| `decided` | A human decided | Authoritative until superseded |
| `deprecated` | No longer true; kept to prevent reuse | Do not use |

If a claim has no anchor and no confidence label, it is not ready. Move it to `UNKNOWNS.md` or delete it.

## IDs

- Business rule: `BR-<CONTEXT>-###`.
- Architecture decision: `ADR-###`.
- Open question: `Q-###`.
- Assumption: `A-###`.
- Feature readiness report: `docs/sdd/features/<feature-id>/READINESS.md`.

IDs are stable. Never renumber; mark superseded/obsolete instead.

## Frontmatter and freshness

Put a small machine-readable block at the top of each knowledge doc:

```yaml
---
sdd:
  kind: domain
  scope: billing
  confidence: mixed
  sources:
    - src/main/java/com/acme/billing/**
    - src/test/java/com/acme/billing/**
  verified: 2026-11-28
  baseline: 4d26b8f
---
```

Rules:

- `kind`: `agents`, `project`, `domain`, `architecture`, `glossary`, `decisions`, `quality`, `index`, `unknowns`, `autonomy`, `readiness`, `feature-readiness`, `sources`, `state`.
- `scope`: `global` or a bounded context/module.
- `confidence`: `verified`, `inferred`, `mixed`, `assumed`, `decided`.
- `sources`: globs/paths used as evidence. Be specific; avoid `**/*` and generated metadata. Do not use `docs/**` unless the doc intentionally depends on the whole docs tree; broad globs make every doc stale on any edit and hide real drift. For Java, use `src/main/java/**` and `src/test/java/**`; for Maven/Gradle modules, include the module path.
- `verified`: date of last verification, not last edit.
- `baseline` (optional): the git commit the evidence was checked against; record it when the repo is a git checkout.

If the team does not want frontmatter, use `docs/sdd/evidence.json`. Do not omit provenance.

Readiness reports are evidence about code, not about other docs. `READINESS.md` and feature `READINESS.md` must include the relevant `src/main/**` and `src/test/**` (or module) sources; a docs-only readiness report is invalid because it can never go stale on a code change and would certify A's own prose.

## Document rules

### AGENTS.md

- Commands to install, build, test, lint, typecheck, and run.
- Repo map: top-level directories/modules and what lives there.
- Feature read order: `AGENTS.md` → `PROJECT.md` → relevant domain/architecture/glossary/decisions/quality → `INDEX` → code/tests.
- Hard boundaries: modules not to touch, forbidden dependencies, secrets, generated files.
- Context rules: A writes docs; B is read-only; B reports live in `docs/sdd/features/`.
- Keep it a router, not an encyclopedia. Codex merges AGENTS.md up to 32 KiB; use nested files in monorepos.

### PROJECT.md

- One-sentence product definition.
- Users/roles and their jobs.
- Goals and non-goals. Non-goals stop scope creep.
- Business constraints: compliance, SLAs, pricing, regional differences.
- Success/failure definitions.
- External systems and contract owners.

### DOMAIN.md and domain/<context>.md

- Bounded context and relationships.
- Core entities and lifecycles/state machines; states and transitions only, not fields.
- Invariants: conditions that must always hold.
- Business rules table: `ID | rule | evidence | test | status`.
- Edge cases, exceptions, role/permission differences.
- Explicit unknown rules.

Example:

```md
| ID | Rule | Evidence | Test | Status |
|---|---|---|---|---|
| BR-BILLING-003 | Refunds within 30 days are auto-approved; older refunds require manual approval | `src/main/java/.../RefundPolicy.java#refund` | `RefundPolicyTest.java` | verified |
```

### ARCHITECTURE.md

- C4 context: system, actors, external systems.
- C4 container: apps/services/data stores/queues and responsibilities.
- Component view only where it affects understanding.
- Key flows: request path, async path, realtime/live-update transport (WebSocket/SSE), auth, payments, data consistency.
- Boundaries and coupling rules.
- NFRs: performance, availability, scalability, observability.
- Failure modes and degradation.
- Build & runtime: wrapper, JDK, DB/containers, run commands.
- Anchors: entry files/modules.

### GLOSSARY.md

Table: term, definition, aliases/abbreviations, counterexample, code anchor, status (`canonical`, `deprecated`, `ambiguous`). Include bilingual mapping when code and business language differ.

### DECISIONS.md

Index table: ID, title, status, date, affected scope. Each ADR: context, decision, consequences, alternatives, status, supersedes. Human answers and review feedback that change future work become ADRs.

### QUALITY.md

- Test layers and directories.
- Commands and CI gates.
- `BR-* → test` mapping; mark rules without tests.
- **Observed runs**: command, environment, date, result, and what the run did **not** cover. A command table alone is not a run.
- Risk hotspots, flaky tests, manual checks.
- Runtime prerequisites: DB, Docker, containers, external services, locale/timezone/encoding.
- Acceptance format for SDD frameworks (Given/When/Then or EARS), without producing specs.

### INDEX.md

- Capability → entry point → rules → tests → docs.
- **All interface/transport entry points**, not just REST/JSF: include WebSocket/SSE, messaging consumers, batch/file scanners, scheduled jobs, CLI entry points, and framework auto-exposure (Spring Data REST, Actuator, Swagger/OpenAPI, GraphQL, static resources). If a starter may auto-expose endpoints, list it or mark runtime exposure `UNVERIFIED`; do not assume only hand-written controllers exist.
- "To change X, start at Y" recipes.
- Stable anchors with last verified date.
- Synonyms and legacy names.

### UNKNOWNS.md

One entry per decision:

```md
### Q-004: Refunds older than 30 days
- Status: open
- Scope: domain:billing
- Impact: high
- Reversibility: hard
- Blocking: no
- Found: `RefundPolicy.java` only allows manual approval; no policy doc.
- Decision needed: auto-deny, auto-approve, or keep manual approval?
- Options: A) keep manual (recommended) B) auto-deny C) auto-approve
- Default if unanswered: A, tagged `A-002` in the readiness report.
- Answer / ADR: pending
```

### AUTONOMY.md

At bootstrap, A may create one conservative policy marked `confidence: assumed`. After the human confirms it, the file is human-owned (`confidence: decided`); A never edits confirmed content. Refresh may propose a diff but must not apply it without confirmation.

- What A may infer without asking.
- Hard stops that require a human.
- Default when unsure (preserve current behavior + smallest reversible change).
- Question budget (≤5 per run; refresh defaults to `UNKNOWNS.md` and asks only blocking/high-impact questions).
- Stop conditions for bootstrap/refresh.
- Never include secrets or customer data.

### READINESS.md

- Level (L0–L4).
- 6 dimension scores with evidence.
- Per-context scores, not one global number.
- Calibration results (3 unseen features, 2/3).
- Gaps with evidence and suggested next actions.
- Residual risks; do not overclaim.

## Anti-patterns

- File-by-file or function-by-function summaries.
- Giant `AGENTS.md` that repeats domain docs.
- Schemas/endpoints copied into Markdown.
- Empty sections created to look complete.
- Assumptions presented as verified facts.
- Docs with no owner, source, or verification date.
- Replacing README/ADRs instead of linking them.
- Using docs as a substitute for tests.
- Generating requirements/spec/design/tasks in this skill.
