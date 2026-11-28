# Review packet and independent verification

If the human reviews only the final PR, the PR must carry intent, assumptions, and evidence. Code review alone cannot tell whether the right thing was built.

## PR body template

```md
## 1. Intent
- Original request:
- My interpretation (one sentence):
- Goals / non-goals:

## 2. Spec
- OpenSpec change:
- Key scenarios / acceptance criteria:
- Related `BR-*` / ADRs:

## 3. Assumptions
| ID | Assumption | Evidence | Impact | Validation |
|---|---|---|---|---|
| A-001 | ... | ... | low/medium/high | test/reviewer |

## 4. Diff guide
- Read first:
- Scrutinize:
- Mechanical/generated (safe to skim):

## 5. Verification
| AC | Test | Result |
|---|---|---|
- Commands run:
- Known gaps / not covered:

## 6. Risk and rollback
- Blast radius:
- Rollback:
- Monitoring/alerts:

## 7. Open questions
- None / list
```

Rules:

- Put the spec/intent before the diff.
- Link the OpenSpec change and `docs/sdd/changes/<id>/`.
- Keep the diff focused. If it exceeds a few hundred lines, split it or use a feature flag.
- Separate mechanical changes (formatting, generated files) from semantic changes.
- Do not hide assumptions in commit messages.
- If there are no assumptions, say so explicitly.

## Independent verifier rubric

The verifier must not be the same context that wrote the implementation. It reads the spec first, then the diff.

### Completeness

- [ ] Every acceptance criterion has a corresponding test or an explicit manual check.
- [ ] Every `BR-*` touched by the change is still satisfied.
- [ ] Tasks in `tasks.md` are checked or explicitly deferred.
- [ ] No unrelated changes.

### Correctness

- [ ] Behavior matches the spec, not just the tests.
- [ ] Happy path, error path, and edge cases are covered.
- [ ] Permissions/auth/pricing paths are correct.
- [ ] Data migrations are reversible or explicitly irreversible with approval.

### Coherence

- [ ] Design decisions in `design.md` are reflected in code, or the doc is updated.
- [ ] Naming matches `GLOSSARY.md`.
- [ ] Architecture boundaries respected.
- [ ] `INDEX.md` anchors updated.

### Safety

- [ ] No secrets, tokens, or personal data.
- [ ] No destructive command without approval.
- [ ] Input validation/authorization not weakened.
- [ ] Rollback path is real.

### Verdict

- `PASS`: no critical issues; warnings listed.
- `PASS WITH WARNINGS`: mergeable; follow-ups tracked.
- `FAIL`: critical issue; do not merge; list the exact spec/AC and evidence.

## Loop limits

- Max 3 fix/verify loops. If still failing, stop and report:
  - what was attempted,
  - the failing AC/rule,
  - the evidence,
  - the smallest decision needed from a human.
- Do not spin or silently lower the bar.

## Acceptance → decision

- PR accepted: promote assumptions to `DECISIONS.md`; update `DOMAIN.md` if a rule was clarified; archive the OpenSpec change; refresh docs.
- PR rejected: convert the review into a new change input; if the gap was context, update the docs first.
- Repeated review comment: add it to `QUALITY.md` or this rubric.
