---
sdd:
  kind: autonomy
  scope: global
  confidence: assumed
  sources:
    - docs/PROJECT.md
    - docs/domain/**
  verified: <YYYY-MM-DD>
---

# Context autonomy policy

<!-- A creates this file at bootstrap with one conservative assumed policy. After
     human confirmation it is human-owned; do not auto-change confirmed content.
     Change `confidence` to `decided` only after confirmation. Keep ≤100 lines. -->

## A. What A may infer without asking

- Facts directly supported by code/tests/ADRs.
- Conventions consistent with existing patterns.
- Reversible, internal, low-impact assumptions.
- Build/test/run facts discoverable from wrappers and config.

## A. What A must ask before assuming

- Irreversible data changes; destructive schema changes.
- **Remote access/permission policy changes**: who can call a remote endpoint, role grants/denials, enabling auth, widening remote attack surface.
- Encryption, privacy, compliance.
- Pricing, billing, refunds, payouts, funds.
- Public API/CLI breaking changes.
- New external services or paid dependencies.
- Contradictory high-impact evidence.
- Facts that exist only outside the repo (policy, roadmap, owner decision).

Additive annotations on a **local, non-remote** component (e.g. a local `@Schedule` scanner) that do not enable security and are no-ops in the current runtime are not automatically hard stops; B may treat them as `READY_WITH_ASSUMPTIONS` with external-runtime verification.

## A. Defaults when unsure

1. Preserve current behavior.
2. Smallest reversible assumption.
3. Record `A-*`; surface in the readiness report.
4. Stop if irreversible/security-sensitive.

## A. Question budget

- At most 5 high-impact questions per run.
- Bootstrap asks must-ask questions after evidence is exhausted.
- Refresh defaults to writing non-blocking gaps to `UNKNOWNS.md`; ask only blocking/high-impact questions.
- Never ask a question that code/tests/docs can answer.

## B. Feature readiness

- B is non-interactive; it does not ask questions.
- B only outputs `READY` / `READY_WITH_ASSUMPTIONS` / `NOT_READY` + gap list.
- B never writes project docs or SDD artifacts.

## Stop conditions

- Blocking unknown with no safe default.
- Check hard errors (secrets, broken evidence).
- Two A→B rounds without READY.
- Irreversible/high-risk context change without human confirmation.

## Forbidden

- Committing secrets or customer data.
- Running destructive commands without approval.
- Editing generated/vendored paths.
- Silently changing a business rule.
- Generating requirements/spec/design/tasks/PR content.
