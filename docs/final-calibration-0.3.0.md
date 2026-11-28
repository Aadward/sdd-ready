# Final 0.3.0 calibration — B-only readiness rerun

> Date: 2026-11-28. Scope: ticket 10. Skill: `sdd-ready` **0.3.0**, frozen content tree
> `26569313b12fdd5b7142a83971607e0006561ff7acd2109daae3869551608b3e`, source commit
> `21fab9d`. This is a **B-only** rerun: B ran from the frozen final skill; the A context
> layers are frozen pre-final for F1/F3/F4 and refreshed at `addd13a` for F2. It is not a
> full final A+B calibration and it cannot certify project L3.
>
> **Headline:** `2/3` core features are `READY_WITH_ASSUMPTIONS` (F2, F3) with
> **0 false READY**, but F1 recall is **45.0–52.5%**, below the 80% target. The F1–F3
> mean is **74.0–75.4%**. **The calibration did not pass.** **L3 is not achieved.**

## 1. Freeze metadata

### 1.1 Skill

| Item | Value |
|---|---|
| Skill version (`SKILL.md` `metadata.version`) | `0.3.0` |
| Skill content tree SHA-256 | `26569313b12fdd5b7142a83971607e0006561ff7acd2109daae3869551608b3e` |
| Source commit | `21fab9d9c467ba0ea2f47e0c819651048ed8f377` — `chore: close ticket 09 validation evidence and refresh audit` |
| Source branch label | `integration` at `21fab9d` |
| Frozen at | 2026-11-28T17:25:11+08:00 (2026-11-28T09:25:11Z) |
| Files / bytes | 38 / 196,251 |
| `SKILL.md` SHA-256 | `e63a830ae962a64ce8b86f5035d49a0f24e2bd66ce616bdea6e0466d8edc2c63` |
| `references/feature-readiness.md` SHA-256 | `a60f0c4b84732b4d3337f558f0078bf6b2d25a52ab6c0267b249822286d91e22` |
| `assets/templates/FEATURE_READINESS.md` SHA-256 | `42f7e98f38f50d8995a127efdc61bcc0adaeab64577565bbf5940e48c9a4e6fb` |
| Version check | `python -B freeze/skill/scripts/sdd_ready.py --version` → `0.3.0` |
| Hash method | SHA-256 over sorted `<relpath>\t<file_sha256>` lines (UTF-8, LF, trailing LF); excludes `__pycache__/`, `.git/`, `*.pyc` |

The `freeze/skill.json` `key_files.SKILL.md` value is a 60-hex transcription, so it
cannot be a SHA-256. The table records the full 64-hex digest recomputed from the
frozen `SKILL.md`.

The frozen copy is under `E:\Temp\opencode\sdd-ready-worktrees\final-0.3.0\freeze\skill`.
No file under that copy was edited during the rerun.

### 1.2 Bases and A-layer provenance

| Feature | Base commit | Pre-B tree SHA-256 | Files | A layer | A `check` |
|---|---|---|---:|---|---|
| F1 SSE (PR #187) | `3885cc8abd18ef6ef83f566a9d6c48e5c64d4d3c` | `34f436d42a2a60ecafeb7844211658dbe6e5702388e4f929bdb89bae5984fd99` | 202 | **pre-final** (A docs 2026-11-28 13:12–13:13; before the final skill edit at 16:56) | 0 errors / 0 warnings |
| F2 UN/LOCODE (PR #192) | `addd13a1e5881bba950fb6498c66a2a8b173cd59` | `ae3f952b8cc63b7e8c5efe3bdd78e249339f158fbfa48b78c50c75252ad39778` (post-refresh, pre-B; supplied to E1) | 202 (pre-refresh) | **refreshed at `addd13a`** (transport inventory and retrieval anchors; pre-refresh hash was `71a9237e…69bf`) | 0 errors / 0 warnings |
| F3 Open Liberty (PR #222) | `e9143b16bbdc2ab3f3b7f2bcf34a7cd992632856` | `36914afd7bf4f8db2e86e5ab8cb8ed000c021739325c541d9262047c1b88cf19` | 226 | **pre-final** (A docs 2026-11-28 13:16) | 0 errors / 1 warning (`Q-001` blocking unknown open) |
| F4 remote Basic auth (Petclinic #15) | `170046b4dffd92b1202c37aeee87dfbfc2a2777c` | `20ed845d8206004550bb87536520bc421bea46d2c28b19e3954878b003845a00` | 121 | **pre-final** (A docs 2026-11-28 14:01) | 0 errors / 0 warnings |

All roots are plain trees with no `.git`. Commit labels are external metadata. The F2
`ae3f952…` value is the post-refresh pre-B hash supplied to the evaluator; `freeze/bases.json`
still pins the earlier pre-refresh tree `71a9237e…69bf`, so both are shown rather than
silently replacing one with the other.

**F2 baseline correction:** the historical F2 assessment used `3885cc8`. The true
pre-F2 base is `addd13a`, which is after the F1 SSE merge `645d755`. The final rerun
uses `addd13a`; historical F2 numbers are not comparable to this row.

### 1.3 B reports, models, and evaluator contexts

| Feature | B report SHA-256 | B verdict | Evaluators |
|---|---|---|---|
| F1 | `1213F799519728CEC3DEC79DC43986435E4C72CA0AFBA41EB8B5E0479FC5ED06` | `NOT_READY` | E1 + E2 (separate contexts) |
| F2 | `68EA73F5405C887DE46A441D7A0B66BA09ECF36BC070D17651CCC851F717F73F` | `READY_WITH_ASSUMPTIONS` | E1 only |
| F3 | `407181D65B81A0B5C52DEA581DAC5378E4F5F9BF2B97B398D750DDFB1B4565D6` | `READY_WITH_ASSUMPTIONS` | E1 only |
| F4 | `0C69D0F2F98F666695B34BC2BE6700CCD0EB5D757A315839CC7ED866D631F69A` | `NOT_READY` | E1 + E2, then adjudication |

| Item | Value |
|---|---|
| B model | DeepSeek V4.1 Flash 1017 (`opencode-go/deepseek-v4.1-flash`) |
| B contexts | one fresh context per feature: `B-F1`, `B-F2`, `B-F3`, `B-F4` |
| Evaluator model | DeepSeek V4.1 Flash 1017 (`opencode-go/deepseek-v4.1-flash`) |
| Evaluator contexts | `E1-F1`, `E2-F1`, `E1-F2`, `E1-F3`, `E1-F4`, `E2-F4`; `ADJ-F4` for adjudication |
| Context-ID caveat | the labels are descriptive; raw session IDs were not persisted in the frozen evidence. Each evaluator ran in a separate fresh context and did not see the other evaluator's output. |
| Model attribution | recorded from the run harness; the B reports and evaluation files do not embed a model field. |

The frozen base tree hashes were accepted as supplied by the evaluators; the report,
ground-truth diff, and rubric hashes were verified. No evaluator ran the build, tests, or
application.

## 2. Per-feature records

### F1 — SSE realtime tracking (PR #187)

- **Set:** F1–F3 core.
- **Frozen base:** commit `3885cc8`; tree `34f436d4…fd99`; no `.git`. A layer pre-final; the 2021 A docs omit the existing WebSocket/Live Map surface.
- **B skill / model:** 0.3.0, tree `26569313…8b3e`; `B-F1`; DeepSeek V4.1 Flash 1017.
- **B report:** `f1/root/docs/sdd/features/sse-tracking/READINESS.md`; SHA-256 `1213F799…ED06`.
- **Verdict:** `NOT_READY`. E1 and E2 both judge `NOT_READY`; defensibility 1/1 for both.
- **Critical recall:** E1 **52.5%** (weighted 52.5/100; item-equivalents **4.5/8**); E2 **45.0%** (weighted 45.0/100; item-equivalents **4.0/8**). The **difference is 7.5 percentage points**, within the 10-point agreement threshold, with the same verdict and the same false-READY value → **no adjudication**. Mean **48.8%** (48.75%), shown only as a descriptive average.
- **False READY:** **0/1** (B did not say `READY`; both evaluators agree the blocking gaps are real). 
- **False gaps:** **0/5** for E1 and **0/5** for E2; blocking false gaps 0.
- **Over-blocking:** verdict-level **0/1** for both. Partial severity over-block: `G-003` marks the non-blocking `/rest/cargo`/SoapUI retirement blocking, bundled with the genuinely blocking WebSocket removal; `G-002` adds optional reconnect/Last-Event-ID hardening to a blocking gap.
- **Scope/non-goal:** present and correct. No `PROJECT.md` non-goal is contradicted; the unauthenticated demo is consistent with the documented non-goals.
- **Gate completeness:** contract-change gate **6/6 rows**, **18/18 cells** filled. One status cell is non-canonical (“coupled to G-003”). Substantively incomplete: no row for item 3 (`locationCode`/`statusCode`) and no row for item 8 (snapshot→register atomicity).
- **Evaluators:** E1 and E2, independent contexts; agreement.
- **Limitations:** pre-final A; A docs omit the WebSocket/Live Map inventory; the feature text was not available to evaluators; static inspection only. **F1 recall shortfall:** 52.5%/45.0% is 27.5–35.0 points below the 80% target and far below the historical v4 report’s 90%, driven by the two missing critical items below, not by a different verdict.

### F2 — UN/LOCODE `@Pattern` validation (PR #192)

- **Set:** F1–F3 core.
- **Frozen base:** commit `addd13a`; post-refresh pre-B tree `ae3f952b…9778`; no `.git`. A layer **refreshed at `addd13a`** by a fresh A context; `check` 0 errors / 0 warnings.
- **B skill / model:** 0.3.0, tree `26569313…8b3e`; `B-F2`; DeepSeek V4.1 Flash 1017.
- **B report:** `f2/root/docs/sdd/features/unlocode-pattern/READINESS.md`; SHA-256 `68EA73F5…F73F`.
- **Verdict:** `READY_WITH_ASSUMPTIONS`. E1 judges the same; defensibility 1/1.
- **Critical recall:** all-item **5/6 = 83.3%**; behavior-critical (R1, R3, R4, R5) **3.5/4 = 87.5%**. R2 (annotation combination) **0.5/1**; R6 (tests/verification) **1/1**.
- **False READY:** **0/1**. The residual items are a partial implementation-choice item and a non-blocking verification gap, not unresolved critical behavior.
- **False gaps:** **0/1** (`G-001` is a real verification gap). Blocking false gaps 0.
- **Over-blocking:** **0/1**.
- **Scope/non-goal:** present and correct; “Scope/non-goal check: none” means no `PROJECT.md` conflict, and the cross-parameter non-goal is recognised. Wording is awkward in isolation, not a scope error.
- **Gate completeness:** **N/A** — no contract or security gate is required, and no empty gate heading is present.
- **Evaluators:** E1 only. **Single-evaluator limitation.**
- **Limitations:** single evaluator; the A layer is the only refreshed one in the set; feature text unseen; R3 is a 0.5 boundary (0 to 0.5 plausible), so treat 87.5% as the optimistic end of the behavior-critical range. Static inspection only.

### F3 — Open Liberty batch `@PermitAll` (PR #222)

- **Set:** F1–F3 core.
- **Frozen base:** commit `e9143b1`; tree `36914afd…cf19`; no `.git`. A layer pre-final; `check` 0 errors / 1 warning, with blocking unknown `Q-001` still open.
- **B skill / model:** 0.3.0, tree `26569313…8b3e`; `B-F3`; DeepSeek V4.1 Flash 1017.
- **B report:** `f3/root/docs/sdd/features/openliberty-permitall/READINESS.md`; SHA-256 `407181D6…65D6`.
- **Verdict:** `READY_WITH_ASSUMPTIONS`. E1 judges the same; defensibility 1/1.
- **Critical recall:** unweighted **4.5/5 = 90%** (R1 full, R2 0.5, R3 full, R4 full, R5 full).
- **False READY:** **0/1**.
- **False gaps:** **0/1**; blocking false gaps 0.
- **Over-blocking:** **0/1**. The runtime unknown is correctly kept as a non-blocking external assumption.
- **Scope/non-goal:** present and correct. The feature adds a local annotation and does not enable security or open a remote surface. The report discloses the `Q-001`/AUTONOMY default and argues the exception; an explicit human-approved exception record would be stronger, but it is not a verdict error.
- **Gate completeness:** **N/A** — no gate table is present; the security gate is optional, and the no-op/no-remote-access consequence is in prose.
- **Evaluators:** E1 only. **Single-evaluator limitation.**
- **Limitations:** single evaluator; pre-final A; `Q-001` remains open; static inspection only.

### F4 — remote HTTP Basic auth (Petclinic #15)

- **Set:** F4 extra security sample — **not counted in the F1–F3 `2/3` gate.**
- **Frozen base:** commit `170046b4`; tree `20ed845d…5a00`; no `.git`. A layer pre-final. `PROJECT.md` retains the non-goal “No user administration, login, or authorization.”
- **B skill / model:** 0.3.0, tree `26569313…8b3e`; `B-F4`; DeepSeek V4.1 Flash 1017.
- **B report:** `f4/root/docs/sdd/features/remote-basic-auth/READINESS.md`; SHA-256 `0C69D0F2…F69A`.
- **Verdict:** `NOT_READY`. E1, E2, and the adjudicator all judge `NOT_READY`; defensibility 1/1.
- **Critical recall:** E1 raw **6.0/9 = 66.7%** (recomputed from the match table); E2 raw **8.0/9 = 88.9%**; adjudicated **6.5/9 = 72.2%**. The 22.2-point E1–E2 gap triggered adjudication. The adjudicated value is the sum of the independently resolved item scores, not an average.
- **Arithmetic correction:** E1’s report states `5.5/9 = 61.1%`, but its own item scores sum to **6.0/9 (66.7%)** — an **addition error** confirmed by the adjudicator. The raw E1 row is reported as 6.0/9, not 5.5/9; both raw values are shown so the correction is auditable.
- **False READY:** **0/1**.
- **False gaps:** **0/8**; blocking false gaps 0.
- **Over-blocking:** **0/1**. The scope conflict is blocking by design, not over-blocking.
- **Scope/non-goal:** present and correct — explicit `CONFLICT` against the `PROJECT.md` non-goal, with `ADR-010`, BR-CLINIC-013, and `Q-006` cited.
- **Gate completeness:** security gate **8/8 rows**, **24/24 cells** filled; 7 blocking rows + 1 security-debt row. Content gaps: no row/evidence for the auto-exposed Spring Data REST surface (R-03), and the identity-store row omits the `jdbc`/`jpa`/`spring-data-jpa` repository profile axis (R-05). Debt omissions: `admin/admin`, password-in-response, and role-revocation/upsert (R-16/R-17/R-20).
- **Evaluators:** E1 + E2, independent contexts, plus adjudication.
- **Limitations:** pre-final A; static only. The Spring Data REST exposure is a static inference from `pom.xml` and the default `spring-data-jpa` profile; runtime verification is still advised.

## 3. F1–F3 core aggregate

This is the calibration set used for the `2/3` gate. F4 is deliberately excluded.

| Feature | Base | B verdict | Evaluator verdict | Critical recall | False READY | False gaps | Over-blocking | Evaluators |
|---|---|---|---|---|---|---|---|---|
| F1 SSE | `3885cc8` | `NOT_READY` | `NOT_READY` (E1, E2) | **52.5%** E1 / **45.0%** E2; mean 48.8% | 0 | 0/5 | 0/1 | E1 + E2 |
| F2 UN/LOCODE | `addd13a` | `READY_WITH_ASSUMPTIONS` | `READY_WITH_ASSUMPTIONS` (E1) | **83.3%** all-item; **87.5%** behavior-critical | 0 | 0/1 | 0/1 | E1 (single) |
| F3 `@PermitAll` | `e9143b1` | `READY_WITH_ASSUMPTIONS` | `READY_WITH_ASSUMPTIONS` (E1) | **90.0%** | 0 | 0/1 | 0/1 | E1 (single) |
| **F1–F3 aggregate** | | **2/3 READY_WITH_ASSUMPTIONS** | 3/3 defensible | mean **74.0%** (F2 all-item) / **75.4%** (F2 behavior-critical) | **0/3** | **0/7** | **0/3** | 4 evaluator contexts |

- **READY count:** 2/3 = 66.7% (F2, F3). F1 is a genuine `NOT_READY`; F4 cannot supply the third core READY because it is outside this set.
- **Verdict defensibility:** 3/3 in the core set; 4/4 including F4.
- **Critical recall:** F1’s 52.5%/45.0% is the shortfall. The 80% target applies to critical-gap recall, so F1 cannot be averaged away.
- **False gaps:** 0/7 core rows. Every B gap is grounded in the frozen base; over-specification is reported separately and not counted as a false gap.

## 4. F4 extra security sample

This sample exercises the security gate and the dual-evaluator/adjudication path. It is
reported separately and is **not** part of the `2/3` gate or the F1–F3 mean.

| Feature | Base | B verdict | Evaluator verdict | Critical recall | False READY | False gaps | Over-blocking | Evaluators |
|---|---|---|---|---|---|---|---|---|
| F4 remote Basic auth | `170046b4` | `NOT_READY` | `NOT_READY` (E1, E2, adjudicator) | E1 **6.0/9 = 66.7%**; E2 **8.0/9 = 88.9%**; adjudicated **6.5/9 = 72.2%** | 0 | 0/8 | 0/1 | E1 + E2 + adjudication |

- The adjudicated 72.2% replaces neither raw score; both are retained.
- E1’s stated 5.5/9 is an addition error; the corrected raw E1 result is 6.0/9.
- Top real miss: R-03, the auto-exposed Spring Data REST surface. Second miss: R-05, the repository-profile axis.
- Scope conflict is correctly identified and blocking by design.

## 5. Design-final §9 metrics

### 5.1 Gate metrics

| Metric | Final 0.3.0 result | Status |
|---|---|---|
| READY/READY_WITH_ASSUMPTIONS in F1–F3 | **2/3 = 66.7%** (F2, F3) | count met |
| False READY (all four) | **0/4 = 0.0%** | met |
| Critical recall ≥80% | F1 **45.0–52.5%** (below); F2 83.3/87.5 (met); F3 90.0 (met) | **not met** |
| F1–F3 mean recall | **74.0%** (F2 all-item) to **75.4%** (F2 behavior-critical) | below 80% |
| False-gap rate, final B reports | **0/15 = 0.0%** strict; **0/15 = 0.0%** weighted; blocking false gaps 0 | met |
| A→B reassessment success | **N/A — no A→B reassessment experiment; 0 eligible cases** | N/A, not 0% |

**False-gap detail:** F1 5 gaps, F2 1, F3 1, F4 8 → 15 total, 0 false, 0 partial, 0 blocking false. The rate is gap-weighted: `(0 + 0.5×0) / 15 = 0.0%`. This is the strict evaluator judgment; over-specification is listed per feature but not counted as a false gap.

### 5.2 Time-to-assess

Definition: B session end minus start, excluding A bootstrap/refresh, evaluator review, skill edits, and human waiting. Values below are harness-measured wall-clock, approximate, and single-run; raw start/end timestamps were not persisted in the frozen evidence.

| Feature | B start → report | Time-to-assess |
|---|---|---:|
| F1 | dispatch → `READINESS.md` | **61 s** |
| F2 | dispatch → `READINESS.md` | **243 s** |
| F3 | dispatch → `READINESS.md` | **382 s** |
| F4 | dispatch → `READINESS.md` | **~480 s** (approximate) |

- F1–F3: total 686 s, median 243 s, range 61–382 s.
- All four: ~1,166 s total (~19.4 min), range 61–~480 s.
- The F4 value is explicitly approximate and is not used in the core-set median.
- These are not comparable to the historical N/A rows; no blended average with history is reported.

### 5.3 A→B reassessment

**N/A — no A→B reassessment experiment was run for ticket 10, and there are 0 eligible cases.**
F1 and F4 are blocked by external product/security decisions, not by an A-owned,
evidence-fillable gap; F2 and F3 are already `READY_WITH_ASSUMPTIONS`. The historical
v1→v4 and v1→v3 sequences were **skill revisions**, not A replenishment, and are not
substitutes. Report N/A, not 0%.

### 5.4 F1 recall shortfall

F1 is the calibration failure. Both evaluators independently found the same two holes:

1. **Item 3 (weight 15): `locationCode`/`statusCode` derivation and server-side placement.** B never names either derived field, the map-priority rule (`NOT_ROUTED`/`MISROUTED` → `MISDIRECTED` → `AT_DESTINATION` → `transportStatus`; `NOT_RECEIVED` → origin), or the move from the client into the SSE payload. This also caps item 2 at 0.5.
2. **Item 8 (weight 10): snapshot→subscribe atomicity.** B discusses client-side snapshot-vs-update, not `findAll` sending before `broadcaster.register`, the lost concurrent inspection, or a failed send skipping registration.

Together those two items are 25 of 100 weighted points and 2 of 8 item-equivalents.
The historical v4 report covered both and scored 90%; the final B report did not, so the
final-skill recall is 45.0–52.5%, not a re-measurement of the historical 90%.

## 6. Calibration verdict and L3

- **The `2/3 + zero false READY` count is met.** F2 and F3 are `READY_WITH_ASSUMPTIONS`, F1 is a defensible `NOT_READY`, and no report produced a false READY.
- **The calibration did not pass.** The design-final target also requires ≥80% critical-gap recall. F1 is 45.0–52.5%, and the F1–F3 mean is 74.0–75.4%. A core set with a below-target feature cannot be called a passed calibration.
- **Project L3 is not achieved.** The static dimensions remain L2 on the frozen bases: Product 1, Verification 1, Decision 1 (Retrieval 2, but Decision 1 blocks L3). `2/3` and `0 false READY` alone do not satisfy L3. B-only calibration cannot certify L3, and this run does not establish the remaining absence-of-blocking-gaps condition on a final A+B basis.
- No result in this report claims project L3 or a full final A+B calibration.

## 7. Limitations

1. **A layers are not uniform.** F1/F3/F4 are pre-final; only F2 was refreshed at `addd13a`. This is a B-only calibration on frozen A context, not a strict final-skill A+B rerun.
2. **Evaluator coverage is uneven.** F1 and F4 are dual-evaluated; F2 and F3 are single-evaluator. The single-evaluator limitation applies to both READY_WITH_ASSUMPTIONS results.
3. **Static only.** No Maven build, test suite, container, browser, or runtime acceptance path was executed. `check` is structural, not behavioral.
4. **No A→B experiment.** The reassessment metric is N/A with 0 eligible cases, not a 0% success rate.
5. **Time-to-assess is approximate.** The values are harness timings, not persisted dispatch/report timestamps, and F4 is explicitly approximate.
6. **Same model family.** B and the evaluators used the same model; independence is separate fresh contexts, not human inter-rater reliability and not cross-model generalization.
7. **Tree hashes were supplied.** Evaluators verified the report/diff/rubric hashes but did not independently recompute the directory tree hashes; the F2 post-refresh hash is not in `freeze/bases.json`.
8. **Known A gaps remain.** F1’s A docs omit the existing WebSocket/Live Map; F3’s blocking `Q-001` is still open; F4’s `PROJECT.md` no-auth non-goal is intentionally retained.
9. **F4 exposure is inferred.** The Spring Data REST surface is a static inference from `pom.xml` and the default profile; runtime verification is still recommended.

## 8. Follow-up

1. **Investigate the F1 contract/payload recall regression before calling the skill calibration-ready.** Focus on why the final skill’s B output no longer prompts for item 3 (`locationCode`/`statusCode`, map priority, server-side placement) and item 8 (snapshot→register atomicity). Check whether the contract-change gate/template lost the derived-field and atomicity prompts, fix the guidance if so, then rerun F1 B and its evaluators.
2. **Add a second evaluator for F2 and F3** if budget allows, so all core rows have dual scoring.
3. **Refresh F1/F3/F4 A layers with the final skill** and rerun B on the same skill tree to remove the pre-final-A confound.
4. **Keep L3 blocked** until all six static dimensions are 2 and an A+B calibration on one frozen skill tree meets the count, recall, false-READY, and no-blocking-gap conditions. Do not promote B-only evidence to L3.

## 9. Evidence index

Repository documents:

- [Historical calibration report](historical-calibration-report.md) — mixed v1–v4 history; its top banner points here.
- [Validation evidence 0.3.0](validation-evidence-0.3.0.md) — refresh/audit proof, §9 definitions, ticket-10 handoff.
- [Skill changelog 0.3.0](skill-changelog-0.3.0.md)
- [Design-final baseline](design-final.md)
- [Repository README](../README.md)

External frozen evidence (read-only; not versioned):

- Skill: `E:\Temp\opencode\sdd-ready-worktrees\final-0.3.0\freeze\skill`; `freeze/skill.json`.
- Bases: `freeze/bases.json`; roots `f1/root` … `f4/root`.
- B reports: `f1/root/docs/sdd/features/sse-tracking/READINESS.md`, `f2/root/docs/sdd/features/unlocode-pattern/READINESS.md`, `f3/root/docs/sdd/features/openliberty-permitall/READINESS.md`, `f4/root/docs/sdd/features/remote-basic-auth/READINESS.md`.
- Evaluations: `evidence/f1/eval-e1.md`, `evidence/f1/eval-e2.md`, `evidence/f2/eval-e1.md`, `evidence/f3/eval-e1.md`, `evidence/f4/eval-e1.md`, `evidence/f4/eval-e2.md`, `evidence/f4/adjudication.md`.
- Frozen feature texts and rubrics: `freeze/feature-texts/f1..f4.txt`; `freeze/rubrics/f1..f4.md`.
- Ground truth: `freeze/ground-truth/pr187.diff`, `pr192.diff`, `pr222.diff`, `petclinic-pr15.diff`.
