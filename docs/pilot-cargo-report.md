# Cargo Tracker A/B pilot report

> Date: 2026-11-28. Repo: `E:\Temp\opencode\pilots\cargotracker` (Eclipse Cargo Tracker, Java 11/Jakarta EE 10, MIT). Branch: `sdd-ready/bootstrap`; docs commits: `d0dc922`, `465a71d`; source baseline: `4d26b8f`.

## 1. What was run

1. **Isolated read-only analysis (A bootstrap)** — four fresh subagents analyzed separate slices:
   - domain (`domain/**`, `application/**`)
   - architecture (`infrastructure/**`, `interfaces/**`, build/deploy)
   - quality (`src/test/**`, CI, runtime)
   - product/glossary/index (README, UI, REST/JSF entries)
   Each wrote an evidence note under `E:\Temp\opencode\pilot-analysis\cargo\`; the main context synthesized docs. No subagent saw a target feature issue/PR.
2. **A context layer written** into the Cargo clone:
   `AGENTS.md`, `docs/PROJECT.md`, `docs/domain/cargo.md`, `docs/ARCHITECTURE.md`, `docs/GLOSSARY.md`, `docs/DECISIONS.md`, `docs/QUALITY.md`, `docs/INDEX.md`, `docs/sdd/{UNKNOWNS,AUTONOMY,READINESS,SOURCES,STATE}.md`, `docs/sdd/manifest.json`.
3. **Independent audits** — two fresh subagents sampled 18 product/quality claims and 26 domain/architecture claims against code/tests. Reports:
   `E:\Temp\opencode\pilot-analysis\cargo\audit-product-quality.md`,
   `audit-domain-architecture.md`.
4. **B smoke tests** — three fresh B contexts assessed **novel** features (no historical ground truth; not counted as L3 calibration):
   - admin dashboard “Last known location” column → `READY_WITH_ASSUMPTIONS`
   - public REST `GET /rest/tracking/{trackingId}` → `NOT_READY`
   - cargo cancellation before origin receipt → `NOT_READY`
   Reports under `docs/sdd/features/*/READINESS.md`.

## 2. A result

- **Project readiness: L2 (Contextual)**.
  Scores: Product 2, Domain 2, Architecture 2, Verification 2, Retrieval 1, Decision 1.
- Why not L3: Retrieval/Decision <2; 6 blocking unknowns; 3-feature calibration for the current Cargo tree not run; B smoke result 1/3 READY_WITH_ASSUMPTIONS.
- `sdd_ready.py check`: **0 errors, 6 warnings** (all warnings are open blocking unknowns Q-002/003/004/008/012/013).
- `manifest`: 12 docs, 12 fresh after write; feature reports excluded from manifest.
- Build evidence: `mvnw.cmd -DskipTests package` produced `target/cargo-tracker.war`; `mvnw.cmd test` **passed 35/35** (Payara Micro 6.2025.5, JDK 21, ASCII Maven repo junction), then `cargo:run` + SSE smoke verified REST → JMS → cargo update → SSE. Evidence: `docs/sdd/evidence/2026-11-28-runtime-smoke.md`.
- Source binding: frontmatter `baseline: 4d26b8f`; docs commits `d0dc922` + `465a71d`.

### Audit findings + fixes

| Finding | Fix |
|---|---|
| BR-007 `verified` too strong; only NOT_RECEIVED asserted | changed to “code verified / test partial” |
| BR-009 `itinerary == EMPTY_ITINERARY` reference trap | documented in BR-009 + persistence risks |
| BR-015 “CUSTOMS doesn’t change state” wrong | corrected: CUSTOMS → IN_PORT, updates lastKnownLocation |
| BR-005 origin immutability is intent, not guard | documented dual origin sources + public setter |
| BR-003 null-element test missing | marked test partial |
| Q-006 `equals` vs `sameIdentityAs` premise false | resolved; `Location.equals`/`Voyage.equals` delegate to identity |
| domain BR count 24 vs 25 | corrected to 25 |
| domain test count 30 vs 28+2 DTO | corrected; total 35 |
| `INDEX` anchors “ok” self-asserted | status changed to “file exists; check 2026-11-28; symbol not independently audited” |
| `SOURCES` Q-003 cross-ref wrong | fixed to GLOSSARY/`HandlingEvent.Type` |
| `PROJECT`/`AGENTS` missed `@PermitAll` | added; public tracking/REST no auth + short IDs/rate-limit risk |
| success metrics pointed to Q-002 | added Q-016 (success metrics) |
| missing `Delivery.lastEvent` FK / Leg orphanRemoval / JMS-JTA / SSE ordering / persist-vs-merge | added to domain persistence risks + architecture boundaries |

## 3. B results

| Feature | Verdict | Scores (R/D/T/V/Dec) | Main gaps |
|---|---|---|---|
| Admin “Last known location” column | `READY_WITH_ASSUMPTIONS` | 2/2/2/1/1 | `?` vs `Location.UNKNOWN`; no UI test path |
| Public tracking REST | `NOT_READY` | 1/2/2/1/0 | Q-003 Tracking ID, Q-012 timezone, Q-014 REST verification |
| Cargo cancellation | `NOT_READY` | 1/1/1/1/0 | Q-013 actor/auth, cancellation state/cutoff, handling rejection |

B behaved as intended: non-interactive, report + gaps mapped to A docs, `suggested_next_action`, no SDD artifacts. The admin feature shows B can return `READY_WITH_ASSUMPTIONS`; the other two show it blocks on real context gaps rather than inventing a spec.

## 4. Skill changes made from the pilot

1. **Java inventory** (`sdd_ready.py inventory`): detects Maven/Gradle, wrappers, Java version, modules, Spring/Jakarta/Quarkus/Micronaut hints, DB/Testcontainers/Payara, build/test commands, source/entry points. Verified on Cargo (Java 11/Maven/Jakarta/Payara, 103 main/9 test Java files) and 1chz (Java 21/Gradle/Spring Boot, 72/16).
2. **Domain-doc acceptance**: `check` accepts `docs/domain/*.md` as an alternative to `docs/DOMAIN.md`; budget applies per domain file.
3. **Feature-report validation**: `check` validates `docs/sdd/features/*/READINESS.md` shape (verdict/scores/gaps) and accepts bold verdicts.
4. **Code-anchor checker**: `check` now best-effort validates backtick `path#symbol` anchors (file existence + symbol presence); reduces link-only blind spots.
5. **Manifest hygiene**: feature readiness reports are excluded from the project manifest; docs metadata is hashed; `manifest` second run is fresh.
6. **Evidence independence**: `SKILL.md`/`workflow.md` now say A-generated docs are not independent evidence; use a fresh auditor; L3 requires unseen-feature calibration, otherwise max L2.
7. **Parallel analysis guidance**: `workflow.md`/`SKILL.md` now recommend domain/architecture/quality/product-index subagents with evidence notes, then synthesis.
8. **Java test caveat**: `java.md` states `-DskipTests package` is not behavior verification.
9. **Baseline provenance**: docs templates/artifact spec support `baseline: <commit>`; Cargo docs use `4d26b8f`.
10. **Readiness honesty**: Cargo remains L2; no L3 claim without historical calibration.
11. **Observed-run rule**: Verification 2 now needs at least one observed successful run (test/smoke) with command, environment, date, result, and limits; a command table alone is at most 1. `QUALITY.md` template has an `Observed runs` table.
12. **Environment traps**: record locale/timezone/encoding assumptions. Cargo runtime smoke found `completionTime` parsing depends on the JVM locale (`PM` → 500 on a Chinese host); this is now Q-017 and a Java adapter warning.
13. **Remote-auth checklist**: B must resolve activation/fail-closed coverage, default/enablement, role matrix, identity/bootstrap, authority mapping, 401/403/CSRF/CORS, and client/test migration before a non-blocking verdict. Credential hashing/TLS are security debt, not automatic blockers.
14. **Calibration baseline**: passing 3 features on an older tree does not certify the current tree; calibration must use the same context/baseline or justify representativeness.
15. **False-READY validator**: the unfilled `READY / READY_WITH_ASSUMPTIONS / NOT_READY` template previously matched as `READY`; the template now uses `<...>` and `check` rejects menus/placeholders.
16. **Evidence provenance**: readiness templates now include `src/main/**` and `src/test/**`; docs-only readiness reports are invalid and source patterns that match no files are warned.
17. **Zero false READY gate**: L3 calibration now fails on one false READY, independent of the 2/3 count.
18. **Observed-run reconciliation**: local dependency/container downloads are allowed for a recorded verification run; compile-only/skipped/zero-test/context-start-only runs do not count; manual acceptance runs count for the path exercised; no run caps at L2.
19. **Java security discovery**: `SecurityFilterChain`, method-security enablement, `@RolesAllowed`/`@PermitAll`, `web.xml` constraints, `@Remote`, and namespace checks are now explicit.
20. **Tooling fixes**: `manifest --write` reports freshness after reset; unresolved `sdd.sources`/`verified` placeholders and zero-match source patterns warn; `UNKNOWNS` capacity is aligned (≤30 open / 160 lines).

## 5. Remaining gaps

- **Current-tree calibration**: the 3 Cargo B reports are novel smoke tests without ground truth; the historical calibrations use older frozen bases. Current Cargo still needs its own 3-feature calibration for L3.
- **Full test run**: done (35/35) on JDK 21 + Payara Micro 6.2025.5; record is in `docs/QUALITY.md` and `docs/sdd/evidence/2026-11-28-runtime-smoke.md`.
- **Auth/timezone/Tracking ID/CLAIMED/REST async** are business decisions; B correctly returns `NOT_READY` when touched. Q-017 (locale-dependent `completionTime`) is a new contract gap found by runtime smoke.
- **UI/manual smoke**: REST→JMS→SSE was verified with `curl`; browser rendering/marker movement was not visually validated.
- **Audit tooling**: anchor checker is best-effort; symbol resolution not AST-based.

## 6. Historical calibration (follow-up)

Four historical features were run on frozen pre-feature plain trees (no `.git`), with A not seeing feature text and B not seeing PR diffs:

- F1 PR #187 SSE replaces WebSocket: v1 false READY → v2/v3 `NOT_READY`; v4 with contract inventory checklist `NOT_READY`, critical recall **90%**.
- F2 PR #192 UN/LOCODE `@Pattern`: `READY_WITH_ASSUMPTIONS`, recall 83%.
- F3 PR #222 Open Liberty `@PermitAll`: v1 over-blocking → v2 `READY_WITH_ASSUMPTIONS`, recall 80%, 0 blocking false gaps.
- F4 PR #15 Petclinic remote HTTP Basic auth: v1 `NOT_READY`, 0 false READY, critical recall 72% (6.5/9), 1 debt over-block; v2 94.4–100%; v3 final-skill rerun: `NOT_READY`, **9/9 = 100% recall** (two independent evaluators), **0 false READY**, **0 over-blocking**, 8 blocking access-contract gaps + 1 security-debt + 1 verification gap, explicit `PROJECT.md` non-goal conflict, auth-enabled negative tests required.

Final: **4/4 verdicts defensible, 0 false READY**, Cargo F1–F3 remain 2/3 READY_WITH_ASSUMPTIONS with ~84% average recall, F4 reaches 100% in the final-skill rerun; overall average ~88%. B calibration passes; **project readiness remains L2** because static Product/Verification/Decision dimensions are not all 2. Full details and evidence: [`docs/historical-calibration-report.md`](historical-calibration-report.md).

Skill fixes from this calibration: contract-change gate, contract inventory checklist (field mapping/retirement), security-change classification, 8-row remote-auth decision table with debt-vs-blocker classification, scope/non-goal conflict check, implementation-choice vs gap, A transport/auto-exposure inventory, observed-run verification, zero-false-READY gate, no A pre-judgment of calibration features.

## 7. Evidence commands

```bash
# in the Cargo clone
python <skill-dir>/scripts/sdd_ready.py check --root .
python <skill-dir>/scripts/sdd_ready.py manifest --root .
git log -1 --pretty=format:"%h %s"
```

Expected:
- `check`: 0 errors; 6 warnings (blocking unknowns).
- `manifest`: 12 fresh.
- docs commits `d0dc922` + `465a71d`; source baseline `4d26b8f`.
