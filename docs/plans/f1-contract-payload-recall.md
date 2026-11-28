# Follow-up plan: F1 contract/payload recall

Status: planned, not started  
Date: 2026-11-28  
Owner: TBD

## Why this exists

The final 0.3.0 B-only calibration is recorded in
[`docs/final-calibration-0.3.0.md`](../final-calibration-0.3.0.md):

- F1–F3: 2/3 `READY_WITH_ASSUMPTIONS`, **0 false READY**, but F1 critical recall
  is **45.0–52.5%** (evaluator mean 48.8%), below the 80% target.
- F1–F3 mean recall: **74.0–75.4%**.
- F4 extra sample: adjudicated **6.5/9 = 72.2%**.
- The calibration **did not pass**; project L3 is **not achieved**.

F1's B report missed two critical contract decisions:

1. `locationCode` / `statusCode` derivation, map-priority rules, and server-side
   placement (rubric item 3, weight 15).
2. snapshot→register atomicity and the concurrent-inspection race (rubric item 8,
   weight 10).

The F1 verdict itself (`NOT_READY`) is correct and defensible. The problem is the
**recall of the missing contract decisions**, not the verdict.

## Goal

Raise F1 critical recall back to at least **80%** with **0 false READY** and **no
blocking false gaps**, without overfitting to PR #187 or weakening the readiness
bar. F1 may remain `NOT_READY`; that is the correct verdict for an underspecified
transport change.

## Success criteria

- A fresh B assessment on the frozen F1 base (`3885cc8`) with the final skill
  plus the follow-up changes scores **≥80% recall** on the F1 rubric.
- Two independent evaluators (E1/E2) agree on verdict, false READY, and recall
  within 10 percentage points; otherwise adjudicate.
- **0 false READY**; no blocking false gaps.
- Contract gate covers derived fields, map priority, server-side placement, and
  snapshot lifecycle/atomicity.
- F2/F3 do not regress; full `tests` and `check` pass.
- The final calibration report is updated honestly; no L3 claim is made.

## Phases

### 1. Diagnose the miss (0.5 day)

- Compare the final F1 B report against rubric items 3 and 8.
- Classify the miss: skill guidance gap, template/gate gap, B execution variance,
  or a combination.
- Re-read the contract-change gate, the report template, and the F1 evidence.

**Exit:** a short diagnosis with the exact missing decision language and the
most likely cause.

### 2. Design the smallest sufficient change (0.5 day)

Candidate changes, in order of preference:

1. Strengthen the contract-change gate in
   `sdd-ready/references/feature-readiness.md`:
   - field-level mapping must include **derived fields** and their source →
     target rule;
   - map priority / dictionary rules must name the owning layer (server vs
     client);
   - snapshot vs update framing must include **snapshot→register ordering and
     concurrent-event race**;
   - client state, reconnect, and old-transport retirement remain explicit.
2. Add or adjust a template row only if the prose gate is not enough; keep
   `SKILL.md` to one non-negotiable line plus a link.
3. Add a fixture/checklist only if the change introduces a schema or lint
   contract.

**Exit:** a reviewed diff proposal, with a note on why it should generalize
beyond PR #187.

### 3. Implement and test (1 day)

- Apply the reference/template change.
- Add a focused regression check (fixture or evaluation checklist) that fails on
  the current F1-style omission and passes after the change.
- Run the full harness and `check`.

### 4. Re-run F1 (1 day)

- Freeze the updated skill tree hash.
- Run one fresh B context on the F1 frozen base with the exact feature text.
- Run two independent evaluators with the frozen F1 rubric and ground-truth diff.
- Record raw scores, adjudication if needed, skill hash, and evidence paths.

**Pass condition:** ≥80% recall, 0 false READY, no blocking false gaps.

### 5. Decide and record (0.5 day)

- If F1 passes: update the final calibration report’s F1 row and the calibration
  statement; keep F2/F3 unless the skill change plausibly affects them.
- If F1 fails once: iterate once on the diagnosis, then stop and report the
  residual gap rather than lowering the bar.
- Re-state that project L3 is not achieved unless the full L3 gate is met.

## Out of scope

- Implementing PR #187 or any application code.
- Rewriting the frozen A context layers.
- Re-running F4 unless the skill change plausibly affects the security gate.
- Claiming project L3 from B calibration alone.
- PR/implementation/downstream workflow.

## Open questions

- Is the F1 miss mostly B execution variance? If so, the skill change may be a
  small wording fix rather than a new gate row.
- Should snapshot lifecycle/race be a required contract-gate row, or a
  “gotcha” in the reference?
- After F1 passes, is F1-only sufficient, or should F1–F3 be re-run as a set?
- Do we need a reusable `evals/` harness for future calibrations, or is the
  current external freeze protocol enough?

## Evidence pointers

- Final calibration: [`docs/final-calibration-0.3.0.md`](../final-calibration-0.3.0.md)
- Validation evidence: [`docs/validation-evidence-0.3.0.md`](../validation-evidence-0.3.0.md)
- Historical calibration: [`docs/historical-calibration-report.md`](../historical-calibration-report.md)
- External freeze/evidence: `E:\Temp\opencode\sdd-ready-worktrees\final-0.3.0\`
- F1 rubric: `E:\Temp\opencode\sdd-ready-worktrees\final-0.3.0\freeze\rubrics\f1.md`
- F1 B report: `E:\Temp\opencode\sdd-ready-worktrees\final-0.3.0\f1\root\docs\sdd\features\sse-tracking\READINESS.md`
- F1 evaluations: `E:\Temp\opencode\sdd-ready-worktrees\final-0.3.0\evidence\f1\eval-e1.md`, `eval-e2.md`

## Status

Planned; not started. This is a plan, not a ticket. Create tickets only when the
team is ready to execute it.
