# Downstream backlog (outside the installable `sdd-ready` skill)

Current skill version: **0.3.0**. This backlog is not part of the installable package.

These artifacts live at the repository's `docs/downstream/` level, **not** inside `sdd-ready/`, so installing the skill never ships PR or review material. They are intentionally **not** referenced by `SKILL.md` or the current A/B workflow:

- `review-packet.md` — PR review packet and independent implementation verifier.
- `pr-packet.md` — PR body template.
- `context-pack.md` — feature context pack for an SDD authoring workflow.

They belong to a later stage where implementation and PR review are in scope. Keeping them here avoids deleting useful work while preventing the core skill from drifting into SDD authoring or PR review.

Current scope:

```text
A. Project readiness  -> context docs + project readiness report
B. Feature readiness  -> READY/NOT_READY + gap list
SDD framework         -> requirements/spec/design/tasks/implementation
Human                 -> final product/PR decisions (downstream)
```
