# Question protocol

Goal: minimize human interruption without silently inventing business facts.

**Explore-first, ask-last:** a question is the last resort after the repository evidence is exhausted, not the entry point.

## Contents

- [Who asks](#who-asks)
- [Classify first](#classify-first)
- [Question template (A only)](#question-template-a-only)
- [Batching](#batching)
- [Defaults](#defaults)
- [Hard stops](#hard-stops)
- [Answer handling](#answer-handling)
- [B's gap list is not a question](#bs-gap-list-is-not-a-question)

## Who asks

- **A (bootstrap/refresh)** may ask at most 5 high-impact questions per run. Refresh defaults to writing non-blocking gaps to `UNKNOWNS.md`; only blocking/high-impact questions interrupt.
- **B (assess)** is non-interactive. It never asks; it outputs a gap list with suggested questions/sources.
- A is the only role that writes project docs. B only diagnoses.

## Classify first

| Class | Test | Action |
|---|---|---|
| Inferable | Code/tests/docs give a direct or strongly consistent answer | Use it; cite the anchor |
| Conventional | The repo has a clear existing pattern | Follow it; cite an example |
| Assumable | Reversible, internal, small blast radius | Assume, record `A-*`, surface in readiness report |
| Must ask | Irreversible, security/privacy/compliance, pricing/billing/funds, external contract, public API break, high-impact contradiction | Ask once, with options and a default |
| Human-only | Strategy, legal, organization | Do not delegate; mark as blocking |
| External | The fact is not in the repo (policy, roadmap, owner) | Add to gap list / `EXTERNAL`; do not guess |

Do not ask a question that code/tests/docs can answer. Do not ask a question whose answer would not change the context or readiness.

## Question template (A only)

```md
### Q-004: Refunds older than 30 days
- Status: open
- Scope: domain:billing
- Impact: high
- Reversibility: hard
- Blocking: no
- Searched: `src/.../refund_policy.<ext>`, `tests/.../test_refund_policy.<ext>`, `docs/`
- Why insufficient: code only shows manual approval; no policy doc; two README statements conflict.
- Decision needed: auto-deny, auto-approve, or keep manual approval?
- Options:
  - A. Keep manual approval (recommended; preserves current behavior)
  - B. Auto-deny (less manual work; may hurt customers)
  - C. Auto-approve (best experience; financial risk)
- Default if unanswered: A, recorded as `A-002`.
- Answer / ADR: pending
```

Rules:

- One decision per question. No compound questions.
- Put evidence before the question; state what was searched.
- Options must be concrete, mutually exclusive, and executable.
- Include a recommendation and why.
- Include impact, reversibility, and whether the run can continue.
- Include a default if unanswered.
- Never ask the same question twice; link the answer/ADR next time.

## Batching

- A cap of 5 questions per bootstrap/refresh run; refresh defaults to `UNKNOWNS.md` and asks only blocking/high-impact questions.
- Rank by `impact × blocking`; ask the top 5.
- Group related questions in one message so the human can answer in one pass.
- If the host has no structured question tool, write to `docs/sdd/UNKNOWNS.md` and continue with defaults; tell the user where to answer.
- If a question is blocking, stop after asking; do not guess on irreversible/security items.

## Defaults

Prefer, in order:

1. Preserve current behavior (code is the strongest evidence of current policy).
2. Smallest blast radius and easiest rollback.
3. Consistency with existing patterns.
4. Verifiable by a test or a readiness check.
5. Reversible via config/feature flag rather than a destructive migration.

Record the default as an assumption with its ID, rationale, and validation plan.

## Hard stops

Stop and ask before:

- Deleting or migrating data; destructive schema changes.
- Remote access/permission policy changes (who can call a remote endpoint, role grants/denials, enabling auth), encryption, privacy, compliance. Additive local no-op annotations may be assumptions, not hard stops.
- Pricing, billing, refunds, payouts, funds.
- Public API/CLI breaking changes.
- New external services, paid dependencies, or cross-team contracts.
- Acting against a recorded ADR with high impact.
- Any action that cannot be rolled back.

These are policy defaults. The repo's `docs/sdd/AUTONOMY.md` may tighten or relax them; follow the repo policy.

## Answer handling

- Record the answer as an ADR or a `DECISIONS.md` entry; update the affected docs.
- Close the question in `UNKNOWNS.md` with a link to the answer.
- Update `INDEX.md` if the answer changes where code lives.
- If the answer contradicts code, mark the discrepancy: "code is current behavior; decision is intended behavior" and add a follow-up.
- Do not re-ask a resolved question; search `DECISIONS.md` and `UNKNOWNS.md` first.

## B's gap list is not a question

B outputs:

```md
| ID | Missing | Target doc | Why needed | Blocking? | Suggested question/source |
|---|---|---|---|---|---|
| G-001 | Refund policy after 30 days | docs/domain/billing.md#refunds | Required to judge edge case | yes | Ask finance; or find policy doc |
```

B does not call the question tool, does not wait for an answer, and does not update project docs. The user decides whether to run A with the suggested scope/focus.
