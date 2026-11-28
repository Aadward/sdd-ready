# sdd-ready skill

An Agent Skill that answers two questions:

- **A. Project readiness** — does this repository/context have enough project knowledge for most new features?
- **B. Feature readiness** — is this specific feature implementation-ready now, and if not, what context is missing?

It is **framework-agnostic**. It does not generate requirements/spec/design/tasks, does not implement code, and does not open PRs. An SDD framework (OpenSpec, Spec Kit, or your own) owns those.

## A. Project readiness

Modes: `bootstrap`, `refresh`, `audit`.

Produces a compact, evidence-backed context layer:

- `AGENTS.md` — router: commands, read order, hard boundaries, context rules.
- `docs/PROJECT.md` — why/who/scope/non-goals/constraints.
- `docs/domain/<context>.md` or `docs/DOMAIN.md` — invariants and `BR-*` rules.
- `docs/ARCHITECTURE.md` — boundaries, flows, NFRs, build/runtime (or its content merged into `AGENTS.md`; L3 requires the content, not the file).
- `docs/GLOSSARY.md` — canonical terms.
- `docs/DECISIONS.md` — ADRs (or a merged decisions section; L3 requires the content, not the file).
- `docs/QUALITY.md` — tests, gates, build/runtime, risk areas.
- `docs/INDEX.md` — capability → code → rules → tests.
- `docs/sdd/UNKNOWNS.md` — human decision inbox.
- `docs/sdd/AUTONOMY.md` — what A may infer vs ask.
- `docs/sdd/READINESS.md` — 6 dimension scores, level, calibration, gaps.

A is **explore-first, ask-last**: it reads code/tests/docs, drafts with confidence labels, and only asks at most 5 high-impact questions per run after evidence is exhausted. Refresh defaults to `UNKNOWNS.md` and asks only blocking/high-impact questions. It never hands the user a blank questionnaire.

## B. Feature readiness

Mode: `assess`.

Input: one feature/requirement (sentence or paragraph). Output: `docs/sdd/features/<feature-id>/READINESS.md` with:

- verdict: `READY` / `READY_WITH_ASSUMPTIONS` / `NOT_READY`;
- 5 dimension scores (requirement clarity, domain, technical, verification, decisions);
- evidence, assumptions, and a gap list mapped to A's docs;
- `suggested_next_action` (copy-paste A scope/focus).

B is **non-interactive**: it never asks questions, never writes project docs, and never generates SDD artifacts. If not ready, the user reviews the gaps and decides whether to run A.

## The A/B loop

```text
B assess → READINESS.md
  ├─ READY / READY_WITH_ASSUMPTIONS → hand to the SDD framework
  └─ NOT_READY → user reviews gaps
        → user runs A with suggested scope/focus
        → re-run B assess (max 2 rounds)
```

There is no automatic `--from-readiness` mode.

## Install

- OpenCode project: `.opencode/skills/sdd-ready/`
- OpenCode global: `~/.config/opencode/skills/sdd-ready/`
- Claude Code: `~/.claude/skills/sdd-ready/` or `.claude/skills/sdd-ready/`
- Codex project: `.agents/skills/sdd-ready/` (OpenCode also scans this path)
- Codex user: `~/.agents/skills/sdd-ready/`
- Other hosts: copy the directory; the core is Markdown + optional Python stdlib.

The `name` in `SKILL.md` matches the directory (`sdd-ready`), as required by the Agent Skills spec.

If you copy the helper, keep `scripts/sdd_ready.py` and its sibling
`scripts/sdd_ready_lib/` package together. The launcher imports the package
from the same directory; copying only the launcher will fail.

Claude Code primarily reads `CLAUDE.md`, not `AGENTS.md`. If the repo uses Claude Code, add a one-line `CLAUDE.md` that points to `AGENTS.md` instead of duplicating the content.

## Use

```text
Use sdd-ready to bootstrap this repo. Scope: <module/context>. Explore first; ask at most 5 questions.
```

```text
Use sdd-ready to refresh the context after the last merge. Scope: <context>.
```

```text
Use sdd-ready to assess this feature for implementation readiness: <feature/requirement>. Do not generate a spec.
```

## Helper script

```bash
python <skill-dir>/scripts/sdd_ready.py inventory --root .
python <skill-dir>/scripts/sdd_ready.py check --root .
python <skill-dir>/scripts/sdd_ready.py manifest --root . --dry-run
python <skill-dir>/scripts/sdd_ready.py manifest --root . --write
```

- `manifest` without `--write` is already a dry run; `--dry-run` states that
  intent explicitly, never creates `docs/sdd/manifest.json`, and keeps
  `written: false` in `--json` output. It is mutually exclusive with `--write`.
  `inventory` and `check` never write, so they have no `--dry-run` flag.
- Python 3.9+ standard library only.
- The helper script uses no network, no project scripts, no third-party packages. A may separately run the project's build/test/smoke command as recorded verification evidence; that run may resolve local dependencies or start local containers.
- The implementation lives in `scripts/sdd_ready_lib/`; `scripts/sdd_ready.py`
  is a thin launcher. See `../docs/adr/0001-helper-cli-modules.md` for the
  module split and the 800-line budget interpretation.
- Optional: if Python is missing, perform the same checks manually.
- `check` exits non-zero on hard errors (missing required docs, broken links, secrets); it also checks backtick code anchors (`path#symbol`) as best-effort warnings, enforces the feature-readiness report schema (verdict, five score rows, assumptions and gaps tables, applicable gates, source provenance), and detects stale evidence. Feature reports are point-in-time: their sources must still resolve, but they are excluded from the manifest and are not marked stale when source content changes. It is **structural**: it does not certify the readiness level or L3 calibration gate; verify those from `READINESS.md` and the calibration evidence. `--strict` also fails on warnings. Use `--allow-missing` during bootstrap, then run without it before declaring readiness.

## Scope

- Framework-agnostic; OpenSpec is an optional adapter under `references/openspec-adapter.md`.
- No SDD artifacts, implementation, PR, or review packet.
- PR/downstream material lives outside this installable directory in the repository's `docs/downstream/`; it is not part of the skill package.
- One skill for now; split A/B if the internal split trigger in `SKILL.md` §Size budgets is exceeded.

## License

Proprietary; no open-source grant. The `SKILL.md` frontmatter declares `license: UNLICENSED`.

## Design

See `../docs/design-final.md` for the final consensus and `../docs/research/` for sources.
