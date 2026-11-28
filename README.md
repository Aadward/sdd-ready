# sdd-ready

Make a repository ready for spec-driven development (SDD), and tell the truth about whether a feature is ready to implement.

`sdd-ready` is **framework-agnostic**: it builds the project context layer and assesses feature readiness, but does not generate requirements/spec/design/tasks, implement code, or open PRs.

## Two capabilities

| | A. Project readiness | B. Feature readiness |
|---|---|---|
| Mode | `bootstrap` / `refresh` / `audit` | `assess` |
| Input | repository, docs, code, tests | one feature/requirement |
| Output | context docs + `docs/sdd/READINESS.md` | `docs/sdd/features/<id>/READINESS.md` |
| Question | Is this project/domain ready for most new features? | Is this feature implementation-ready now? |
| Writes project docs? | Yes; A is the only writer | No; read-only diagnosis |

A is **explore-first, ask-last**: it reads code/tests/docs, drafts with evidence/confidence, and only asks at most 5 high-impact questions per run after evidence is exhausted. Refresh defaults to `docs/sdd/UNKNOWNS.md` and asks only blocking/high-impact questions.

B is **non-interactive**: it scores 5 dimensions, returns `READY` / `READY_WITH_ASSUMPTIONS` / `NOT_READY`, and lists missing context mapped to A's docs. It never writes project docs or SDD artifacts.

## Contents

- **`sdd-ready/`** — the Agent Skill (v0.3.0). See [`sdd-ready/README.md`](sdd-ready/README.md).
- **`docs/design-final.md`** — the historical shared design baseline; read its version banner before treating it as current.
- **`docs/pilot-cargo-report.md`** — the Cargo Tracker A/B pilot report, audit fixes, and skill changes.
- **`docs/historical-calibration-report.md`** — 3 historical features on frozen pre-feature trees, evaluator judgments, false-READY/over-block fixes, and the design-final §9 metrics.
- **`docs/final-calibration-0.3.0.md`** — final 0.3.0 B-only rerun: 2/3 READY_WITH_ASSUMPTIONS, 0 false READY, F1 45–52.5% (below the 80% target), F4 scored separately; the calibration did not pass and project L3 is not achieved.
- **`docs/validation-evidence-0.3.0.md`** — refresh and audit proven end to end, with the N/A metric justifications and ticket-10 handoff.
- **`docs/plans/f1-contract-payload-recall.md`** — follow-up plan (not a ticket) for the F1 contract/payload recall regression.
- **`docs/design.md`** — earlier long-form analysis; some sections are superseded.
- **`docs/research/`** — primary-source research and Java pilot candidates.
- **`docs/downstream/`** — PR/review backlog kept outside the installable skill package.
- **`docs/host-loadability.md`** — package validation, host smoke commands, and local results.

## Context layer

```text
AGENTS.md
docs/PROJECT.md
docs/domain/<context>.md  (or DOMAIN.md)
docs/ARCHITECTURE.md
docs/GLOSSARY.md
docs/DECISIONS.md
docs/QUALITY.md
docs/INDEX.md
docs/sdd/UNKNOWNS.md
docs/sdd/AUTONOMY.md
docs/sdd/READINESS.md
```

Every non-obvious claim has an anchor (path#symbol, test, config, ADR) and a confidence label. Docs are refreshed incrementally from evidence; stale docs are guilty until verified.

## Status

- v0.3.0: A/B modes, references, templates, stdlib helper script, per-context readiness, enforced feature-report contract.
- Pilot plan: `eclipse-ee4j/cargotracker` first, 3 historical features, `1chz/realworld-java21-springboot3` as modern control.
- Not in scope: SDD artifact generation, implementation, PR review; those are downstream.

## Install

Copy `sdd-ready/` into your agent's skills directory:

- OpenCode project: `.opencode/skills/sdd-ready/`
- OpenCode global: `~/.config/opencode/skills/sdd-ready/`
- Claude Code: `~/.claude/skills/sdd-ready/` or `.claude/skills/sdd-ready/`
- Codex project: `.agents/skills/sdd-ready/` (OpenCode also scans this path)
- Codex user: `~/.agents/skills/sdd-ready/`

Then ask: “Use sdd-ready to bootstrap this repo” or “Use sdd-ready to assess this feature.”

Validate the package and run the host smokes with the commands in [`docs/host-loadability.md`](docs/host-loadability.md).

## Verify the helper script

```bash
python sdd-ready/scripts/sdd_ready.py inventory --root .
python sdd-ready/scripts/sdd_ready.py check --root .
python sdd-ready/scripts/sdd_ready.py manifest --root . --dry-run
python sdd-ready/scripts/sdd_ready.py manifest --root . --write
```

`manifest --dry-run` reports freshness without writing; it is the explicit form
of the default and cannot be combined with `--write`. Python is optional; no
network, no third-party packages. The implementation is the stdlib package
`sdd-ready/scripts/sdd_ready_lib/`; keep it next to the launcher when copying
the skill.

## Run the CLI fixture harness

The end-to-end harness runs the helper as a subprocess against committed fixture repositories and checks exit codes, JSON shape, human-readable diagnostics, and file effects. It needs only the Python standard library and no network access:

```bash
python -m unittest discover -s tests -v
```

Fixtures live under `tests/fixtures/`; each has a `fixture.json` descriptor. See [`tests/README.md`](tests/README.md) for the fixture format and how to add one. CI runs the harness on push and pull request for Python 3.9 and 3.12 on Linux and Windows.

## License

Proprietary; no open-source grant. The skill declares `license: UNLICENSED` in its frontmatter.
