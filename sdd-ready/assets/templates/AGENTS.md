# AGENTS.md

<!-- sdd-ready:managed:start -->
## 0. What this repo is

<One sentence. Link docs/PROJECT.md.>

## 1. Quick commands

```bash
# install
# build
# test
# lint / typecheck
# run
```

## 2. Repo map

| Path | What lives there | Notes |
|---|---|---|
| `src/main/java/` |  | Java: production code |
| `src/main/resources/` |  | config, messages |
| `src/test/java/` |  | tests |
| `docs/` |  | context docs |

## 3. Read order for a feature

1. `docs/PROJECT.md`
2. Relevant `docs/domain/<context>.md` / `docs/ARCHITECTURE.md` / `docs/GLOSSARY.md` / `docs/DECISIONS.md`
3. `docs/QUALITY.md`
4. `docs/INDEX.md`
5. Code and tests at the anchors; verify freshness before trusting a doc.

## 4. Hard boundaries

- Do not edit: <generated/vendored/secret paths>
- Do not add dependencies: <policy>
- Do not run: <destructive commands>
- Never commit secrets or customer data.

## 5. Context and readiness

- `sdd-ready` A owns this context layer; B is read-only.
- Feature readiness reports live in `docs/sdd/features/<feature-id>/READINESS.md`.
- B does not write project docs or SDD artifacts.
- If a feature is NOT_READY, review its gap list and run A with the suggested scope/focus.

## 6. When uncertain

- Search `docs/DECISIONS.md`, `docs/sdd/UNKNOWNS.md`, and the code/tests first.
- A may ask at most 5 high-impact questions per run after evidence is exhausted; refresh defaults to `docs/sdd/UNKNOWNS.md` and asks only blocking/high-impact questions.
- B never asks; it outputs gaps.
- If no structured question tool exists, write to `docs/sdd/UNKNOWNS.md` and continue with the documented default.

## 7. Feature readiness handoff

- B's report is the input to the SDD framework, not a spec/plan.
- The SDD framework owns requirements/spec/design/tasks.
- Do not put SDD artifacts in this repo's context docs.

## 8. Docs index

| Doc | Use it for |
|---|---|
| `docs/PROJECT.md` | why/who/scope |
| `docs/domain/<context>.md` | rules/invariants |
| `docs/ARCHITECTURE.md` | boundaries/flows |
| `docs/GLOSSARY.md` | terms |
| `docs/DECISIONS.md` | why |
| `docs/QUALITY.md` | verification |
| `docs/INDEX.md` | where to start |
<!-- sdd-ready:managed:end -->

<!-- Host note: Claude Code primarily reads CLAUDE.md. If this repo uses Claude Code,
     add a one-line CLAUDE.md that points here ("Read AGENTS.md first.") instead of
     duplicating the content. Other tools read AGENTS.md directly. -->
