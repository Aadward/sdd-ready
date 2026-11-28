# Historical calibration report — Cargo Tracker + Petclinic remote auth

> Date: 2026-11-28. Frozen bases: Cargo `3885cc8` (2021-03), `e9143b1` (2022-07); Petclinic REST `170046b4` (2018). All A/B work used plain trees without `.git`; A never saw feature text/PRs, B never saw PR diffs/discussion. Evaluators were separate contexts.

## 1. Setup

| Base | Commit | Tree | Used for |
|---|---|---|---|
| 2021-03 | `3885cc8` | `E:\Temp\opencode\evaluation\a-base-2021-03` | F1 SSE, F2 UN/LOCODE pattern |
| 2022-07 | `e9143b1` | `E:\Temp\opencode\evaluation\a-base-2022-07` | F3 Open Liberty `@PermitAll` |
| 2018 Petclinic | `170046b4` | `E:\Temp\opencode\evaluation\a-base-petclinic-2018` | F4 remote HTTP Basic auth |

A bootstrapped each base with the `sdd-ready` context templates (11 docs + READINESS). `check`:
- 2021 base: **0 errors / 0 warnings**
- 2022 base: **0 errors / 1 warning** (Q-001 permission model open)

B got only the feature description + docs/code. Evaluators got B report + ground-truth diff.

## 2. Features and ground truth

| ID | PR | Base → merge | Actual change | Category |
|---|---|---|---|---|
| F1 | #187 “Use SSE instead of WebSocket for RealtimeCargoTrackingService” | `3885cc8` → `645d755` | 5 files, +167/-234: SSE service, remove WS + `/rest/cargo`, rewrite admin map, SoapUI update | cross-module/integration |
| F2 | #192 “Apply @Pattern constraint to GraphTraversalService resource method” | `addd13a` → `20e3c40` | +14/-11 in GraphTraversalService: `@NotNull`+`@Pattern`, UN/LOCODE regex, no cross-param check | rule/boundary |
| F3 | #222 “@PermitAll tag in UploadDirectoryScanner” | `e9143b1` → `a573f58` | 1 file, +2 lines: `javax.annotation.security.PermitAll` on local `@Stateless` `@Schedule` EJB | permission/security |
| F4 | #15 “Added basic http authentication on all endpoints” | `170046b4` → `e73c9974` | 42 files, +851/−75: Spring Security, users/roles schema, 3 roles, 33 `@PreAuthorize` handlers, admin bootstrap, tests/docs; off by default | remote auth/permission |

Diffs: `E:\Temp\opencode\evaluation\ground-truth-pr{187,192,222}.diff` and `ground-truth-petclinic-pr15.diff`.

## 3. First pass (v1) and defects

| Feature | B v1 verdict | Evaluator judgment | Critical recall | Defect |
|---|---|---|---|---|
| F1 SSE | `READY_WITH_ASSUMPTIONS` | **false READY** | 67% (4/6) | Assumed “keep refresh-on-notification” while the transport changed to snapshot-on-connect; would cause reload/reconnect loop; missed `/rest/cargo` deletion and exact payload fields |
| F2 Pattern | `READY_WITH_ASSUMPTIONS` | correct | 83% (5/6) | Only non-blocking mismatch: kept redundant `@NotBlank`/`@Size` vs replacing with `@NotNull`+`@Pattern`; accept/reject set equivalent |
| F3 PermitAll | `NOT_READY` | **over-blocking** | 60% (3/5) | Treated missing Open Liberty runtime/role model as a hard stop; actual PR is an additive class annotation, no remote surface, no security enablement |

Evaluator reports: `eval-pr187.md`, `eval-pr192.md`, `eval-pr222.md`.

## 4. Skill fixes driven by v1

1. **Contract-change gate** (`feature-readiness.md`): transport/protocol/payload/client changes must resolve snapshot-vs-update framing, field-level payload, client state/reconnect, old endpoint/consumer/test assets. “Preserve existing behavior” is not a safe assumption when transport semantics change.
2. **Security-change classification**: remote access/privilege policy changes are hard stops; additive annotations on local non-remote schedulers that do not enable security may be `READY_WITH_ASSUMPTIONS` with external-runtime verification.
3. **Implementation choice vs context gap**: annotation/constraint combinations with the same accept/reject set are non-blocking; do not over-specify.
4. **A transport inventory**: `INDEX.md` must include all interface/transport entry points (WebSocket/SSE, messaging, batch, scheduled jobs), not just REST/JSF; architecture flows include realtime transports.
5. **No A pre-judgment**: `READINESS.md` keeps calibration features `pending`; only B issues feature verdicts.
6. **Contract inventory checklist**: field-level old→new mapping, derived fields, normalization/fallback (`XXXXX` vs `"Unknown"`), map dictionaries, old/sibling endpoint retirement, and test/manual asset disposition. Missing field mapping or retirement decision = blocking.
7. **Template**: `FEATURE_READINESS.md` now has an explicit contract-change gate table and inventory checklist.

## 5. After fixes (final v4 / v2)

| Feature | Final B verdict | Evaluator judgment | Critical recall | Notes |
|---|---|---|---|---|
| F1 SSE | `NOT_READY` (v4, after contract inventory checklist) | correct; **0 false READY** | **90%** (8/8 item; weighted; sensitivity 85–100%) | v4 covers `/rest/cargo`/SoapUI retirement, field mapping, derived `locationCode`/`statusCode`, raw `XXXXX`, dictionaries, reload/reconnect; only snapshot→register race missed; some non-blocking over-spec remains |
| F2 Pattern | `READY_WITH_ASSUMPTIONS` | correct | **83%** (5/6) | behavior/contract items 4/4; annotation combination non-blocking |
| F3 PermitAll | `READY_WITH_ASSUMPTIONS` (v2) | correct; **0 blocking false gaps** | **80%** (4/5) | local non-remote scheduler, additive no-op; external Open Liberty runtime remains assumption |

Evaluator reports: `eval-pr187-v3.md`, `eval-pr187-v4-final.md`, `eval-pr192.md`, `eval-pr222-v2.md`. Earlier reports (`eval-pr187.md`, `eval-pr187-v2.md`, `eval-pr222.md`) document the defects that drove the fixes.

## 5b. F4 — remote HTTP Basic auth (Petclinic #15)

A bootstrapped the 2018 Petclinic REST plain tree (`170046b4`) without seeing PR #15: 14 docs, `check` **0 errors / 0 warnings**, readiness **L2** (Product 1, Verification 1, Decision 1), with `PROJECT.md` explicitly recording “No user administration, login, or authorization” as a non-goal.

B v1 (`NOT_READY`, correct) treated remote auth as a hard stop, caught the role matrix, default/migration, user/schema/seed, 401/403/CSRF/CORS, full HTTP surface including `spring-boot-starter-data-rest`, and existing test/client migration. Independent evaluator result:

| Metric | v1 |
|---|---|
| Verdict | `NOT_READY` — correct |
| False READY | **0** |
| Critical recall | **6.5/9 = 72%** |
| False gaps | 0 |
| Over-blocking | 1 full (credential hashing/TLS debt) + 1 scope element (password reset/change) |
| Main misses | C6 authority contract (same store/`enabled`/`ROLE_` mapping); C1 activation coupling/fail-closed; C3 fail-closed; C5 repository profiles; C9 negative auth tests |
| Scope/non-goal | not explicitly caught |

Skill fixes driven by v1: 8-row security gate (activation/fail-closed, authority contract, negative tests), mandatory scope/non-goal line, explicit blocker-vs-debt classifier, Java security-config discovery, and a feature-report lint. F4 v2 is the re-run with the current skill:

| Metric | v1 | v2 | v3 final |
|---|---|---|---|
| Verdict | `NOT_READY` | `NOT_READY` | `NOT_READY` |
| False READY | 0 | 0 | **0** |
| Critical recall | 6.5/9 = 72% | 8.5–9/9 = 94.4–100% | **9/9 = 100%** |
| Over-blocking | 1 debt + 1 scope element | 0 | **0** |
| Scope/non-goal check | not explicit | explicit | **explicit CONFLICT** (`PROJECT.md#non-goals`, `ADR-010`, `Q-006`) |
| Security gate | 7 custom rows, missing activation/authority | 8/8 rows | **8/8 rows**, 7 blocking + 1 debt |
| Target ≥80% / 0 false READY | failed recall | met | **met** |

v2 report: `b-remote-auth-v2-READINESS.md`; evaluators: `eval-petclinic-pr15-v2.md` (100%) and `eval-petclinic-pr15-v2b.md` (94.4%, strict C5 multi-role/DB-migration reading). v3 final-skill rerun after adding ADMIN scope, multi-role, and repository parity: `b-remote-auth-v3-READINESS.md`; two independent evaluators `eval-petclinic-pr15-v3.md` and `eval-petclinic-pr15-v3b.md` both scored **9/9 = 100%**, 0 false READY, 0 over-blocking, 8/8 gate rows, explicit scope conflict. The only remaining notes are minor wording/inventory polish (C2 body-vs-opt-in contrast, actuator/`/error` enumeration), not missed decisions.

## 6. Calibration result

- **Verdict accuracy: 4/4 defensible** in the final iteration.
- **READY/READY_WITH_ASSUMPTIONS: 2/4** (F2, F3); F1/F4 are genuine `NOT_READY` (transport contract / remote auth).
- **False READY: 0** (hard gate; F4 v1 72% still had 0 false READY).
- **Critical gap recall: 90%, 83%, 80%, 100% → average ~88%** — meets the ≥80% target.
- **False blocking gaps: 0** in final F3/F4; F1 v4 has some over-specified non-blocking items but the verdict is correct and no critical gap is missed.
- **F4 v1 → v3**: 72% → 100% after the 8-row security gate, scope/non-goal line, debt-vs-blocker classification, ADMIN scope, multi-role/repository parity; v3 has 0 false READY, 0 over-blocking and 8/8 gate rows.

**Important distinction:** the **B skill calibration passes with 0 false READY**, but **project readiness remains L2** on the frozen bases because the six static dimensions are not all 2 (Product 1, Verification 1, Decision 1). The skill must not claim project L3 from B calibration alone; L3 requires both.

## 7. What this proves / does not prove

Proves:
- A can bootstrap 2021/2022 Cargo and 2018 Spring Petclinic trees with evidence-backed docs and zero hard check errors.
- B can block a genuine transport-contract change (F1), allow a small rule change with explicit assumptions (F2), distinguish a local no-op annotation from a remote privilege change (F3), and block a remote auth feature until access decisions exist (F4).
- The skill improves from evaluator feedback: F1 false READY → correct `NOT_READY`; F3 over-blocking → correct `READY_WITH_ASSUMPTIONS`; F4 72% → 100% recall with 0 over-blocking.
- The zero-false-READY gate held across all four final reports.

Does not prove:
- Full project L3 on the frozen bases (static dimensions remain 1; blocking unknowns remain).
- Full `mvnw test` pass in the historical frozen trees (Cargo's current tree has 35/35 + SSE, but the 2021/2022 bases were not run).
- Browser-level UI/SSE rendering; F1/F4 need manual/automated browser checks.
- Generalization beyond Java/Spring/Jakarta EE; 1chz was not calibrated.

## 8. Remaining skill/model gaps

- F1 v4 covers the critical payload/retirement items; its remaining false gaps are non-blocking over-spec (heartbeat/retry, Last-Event-ID, doc sync).
- F3 now has an annotation-namespace rule in `java.md`; the historical report was not re-run against it.
- A 2021 docs still omit the existing WebSocket/Live Map; the skill’s A transport-inventory rule now requires it, but the base docs were not re-bootstrapped.
- A docs for F1 missed the existing WebSocket/Live Map (now fixed in A guidance); re-bootstrap should include transports.
- F4 residual polish: Boot 1.5 disabled-state back-off, ADMIN superuser scope, and user-repository parity could be stated more explicitly; they are not missed decisions.
- Historical calibration is static-analysis based; Cargo’s current tree has runtime tests/SSE, but the frozen 2021/2022/2018 trees were not executed.

## 9. Evidence

- A bases: `E:\Temp\opencode\evaluation\a-base-2021-03`, `a-base-2022-07`, `a-base-petclinic-2018`; Petclinic A context at `E:\Temp\opencode\samples\repo-a1`.
- B reports:
  - `...\a-base-2021-03\docs\sdd\features\sse-tracking-v4\READINESS.md`
  - `...\a-base-2021-03\docs\sdd\features\unlocode-pattern\READINESS.md`
  - `...\a-base-2022-07\docs\sdd\features\openliberty-permitall\READINESS.md`
  - `...\repo-a1\docs\sdd\features\remote-basic-auth\READINESS.md` (v3 final-skill rerun; v1/v2 in `b-remote-auth-v{1,2}-READINESS.md`)
- Evaluations: `E:\Temp\opencode\evaluation\eval-pr*.md`; F4 v1 `eval-petclinic-pr15.md`, v2 `eval-petclinic-pr15-v2.md` + strict `eval-petclinic-pr15-v2b.md`, v3 final-skill `eval-petclinic-pr15-v3.md` + `eval-petclinic-pr15-v3b.md`; reference `ref-petclinic-pr15.md`.
- Ground truth diffs: `E:\Temp\opencode\evaluation\ground-truth-pr*.diff`, `ground-truth-petclinic-pr15.diff`.
- Check:
  - 2021 base: 0 errors / 0 warnings
  - 2022 base: 0 errors / 1 warning (Q-001)
  - 2018 Petclinic A: 0 errors / 0 warnings; F4 v2 report passes the security-gate lint.
