# OpenSpec adapter (optional)

OpenSpec is the first SDD framework adapter, **not a core dependency**. `sdd-ready` produces a framework-agnostic Markdown context layer and readiness reports. B (feature readiness) must not mention OpenSpec; the single B boundary rule lives in [feature-readiness.md#what-b-must-not-do](feature-readiness.md#what-b-must-not-do).

Use this adapter only when A detects OpenSpec. Verified against OpenSpec 2.2.0 on 2026-11-28.

## Version detection

```bash
openspec --version
```

| Version | Project context | Workflow |
|---|---|---|
| 2.x | `openspec/config.yaml` (`context:`, `schema:`, `rules:`, `operations:`) | skills: explore/propose/apply/update/sync/archive |
| 1.x | `openspec/project.md` | legacy commands |
| CLI absent | none | Generate the knowledge base; mark adapter as pending |

Do not install OpenSpec during bootstrap. If it is missing, tell the user; do not guess. 2.x npm install requires Node.js 22.20.0+; standalone installs do not require Node.

## Mapping

| OpenSpec | sdd-ready |
|---|---|
| `openspec/config.yaml` `context:` | Short project context + paths to `docs/`. 2.x caps at 50 KB; keep it high-signal. Do not duplicate the knowledge base. |
| `openspec/config.yaml` `rules:` | Per-artifact additions: proposal states non-goals/assumptions; specs cite `BR-*`; design links ADRs; tasks say how to verify. |
| `openspec/config.yaml` `operations:` | Guidance for `apply`/`archive`: read `AUTONOMY.md`, record assumptions. |
| `openspec/config.yaml` `schema:` | Keep `spec-driven` by default. Fork only if artifact set/order must change. |
| `openspec/specs/<capability>/spec.md` | Behavior contract. Link `BR-*`; do not duplicate stable invariants from domain docs. |
| `openspec/changes/<id>/...` | Owned by the SDD workflow, not by sdd-ready. B does not read or write these as readiness artifacts. |
| `openspec validate` | Structural gate for the SDD workflow; not a semantic readiness proof. |

## Suggested config (optional)

Prefer config over a schema fork:

```yaml
schema: spec-driven

context: |
  Project context lives in docs/. Read AGENTS.md first.
  Keep specs behavior-first; cite BR-* rules.

rules:
  proposal:
    - "State goals and non-goals; link docs/sdd/features/<id>/READINESS.md."
    - "List assumptions or say none."
  specs:
    - "Each scenario must be testable; cite affected BR-* rules."
  design:
    - "Link ADRs/architecture boundaries; state rollback."
  tasks:
    - "Include test-first and independent verifier steps; each task says how to verify."

operations:
  apply:
    - "Read docs/sdd/AUTONOMY.md. Assume and record A-*; stop on hard stops."
  archive:
    - "After merge, run scripts/sdd_ready.py manifest --write and refresh affected docs."
```

If `config.yaml` already exists, do not rewrite it. Emit a snippet at `docs/sdd/openspec-config.snippet.yaml` and explain what to merge. v0.1 does not auto-merge YAML.

Keep rules short; OpenSpec warns that verbose rules can make output worse.

## AGENTS.md

- OpenSpec 1.x wrote a managed `AGENTS.md` hand-off; 2.x is skills-only and `init` removes old marker blocks. It does not generate a new `AGENTS.md`.
- Therefore `sdd-ready` owns `AGENTS.md` for 2.x.
- OpenSpec 2.x installs skills under `.agents/skills/` (or global) and links/copies into tool directories. Do not create files with the same names as `openspec-*`.
- For 1.x, if OpenSpec wrote a managed block, use `<!-- sdd-ready:start -->` / `<!-- sdd-ready:end -->` and do not clobber its markers.

## Boundary

- OpenSpec owns requirements/spec/design/tasks and implementation workflow.
- `sdd-ready` owns project context and feature readiness.
- B's `READINESS.md` is an input to the SDD workflow, not an OpenSpec artifact.
- Do not make OpenSpec a prerequisite for A/B. A project can use the context layer with any framework.
