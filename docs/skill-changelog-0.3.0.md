# sdd-ready 0.3.0 — validation and skill changes

> Date: 2026-11-28. Scope: A project readiness + B feature readiness; Java-first, framework-agnostic core.

## What was validated

- **Cargo Tracker runtime**: `mvnw test` **35/35** passed on JDK 21 + Payara Micro 6.2025.5; `cargo:run` served the admin map (HTTP 200), `POST /rest/handling/reports` returned 204, and the same SSE stream updated `ABC123` from `IN_PORT` to `ONBOARD_CARRIER`. Evidence: `pilots/cargotracker/docs/sdd/evidence/2026-11-28-runtime-smoke.md`.
- **Petclinic A bootstrap**: 2018 plain tree, 14 docs, `check` 0/0, readiness **L2**. `PROJECT.md` records “No user administration, login, or authorization” as a non-goal.
- **Petclinic F4 remote auth**: v1 `NOT_READY`, 0 false READY, critical recall 72% (below target), 1 debt over-block, missing C1/C6 halves and scope conflict. v2 94.4–100%; v3 against the final 0.3.0 skill: `NOT_READY`, **9/9 = 100% recall** by two independent evaluators, **0 false READY**, **0 over-blocking**, 8 blocking access-contract gaps, 1 security-debt gap, 1 verification gap, 8/8 gate rows, explicit scope conflict, auth-enabled negative tests.
- **Calibration aggregate**: 4/4 verdicts defensible, 0 false READY, F1–F3 average ~84%, F4 v3 100%, overall ~88%.
- **Final 0.3.0 B-only rerun (ticket 10)**: F1 45.0–52.5%, F2 83.3% all-item / 87.5% behavior-critical, F3 90%, F4 adjudicated 72.2%; **2/3 READY_WITH_ASSUMPTIONS, 0 false READY**, F1 below the 80% target. The calibration did not pass and **L3 is not achieved**. Report: [`final-calibration-0.3.0.md`](final-calibration-0.3.0.md).

## Skill changes

1. **Observed-run Verification**: Verification 2 needs an executed test/smoke/manual path with command, environment, date, result, and limits. Compile-only, skipped/zero-test, and context-start-only runs do not count; no safe run caps at L2.
2. **Local verification downloads**: local package-manager/container downloads are allowed for a recorded run; production data/services remain forbidden.
3. **Remote-auth decision table**: 8 rows (activation/fail-closed, default/migration, role matrix, identity/bootstrap, authority contract, 401/403/CSRF/CORS, client/test migration incl. negative tests, credential/TLS). Access-contract gaps are blocking; credential/TLS/rate-limit/default-password issues are security debt.
4. **Scope/non-goal check**: a feature that contradicts `PROJECT.md` non-goals is a blocking human scope change, not a missing detail; requirement clarity is capped at 1.
5. **Do not copy A's `Blocking: no`**: A marks unknowns non-blocking for bootstrap; B reassesses them for the feature.
6. **Zero false READY gate**: L3 calibration fails on one false READY, independent of the 2/3 count.
7. **Readiness provenance**: readiness reports must cite `src/main/**` and `src/test/**`; docs-only reports are invalid. Source patterns that match no files and unresolved placeholders warn.
8. **Java security discovery**: `SecurityFilterChain`, method-security enablement, `@RolesAllowed`/`@PermitAll`, `web.xml` constraints, `@Remote`, and annotation namespaces.
9. **Tooling**: verdict menu cannot pass as `READY`; security-gate row lint; `manifest --write` reports freshness after reset; `manifest --dry-run` is the explicit no-write mode (mutually exclusive with `--write`); `UNKNOWNS` capacity aligned (≤30 open / 160 lines); `STATE.md` validation fields. The helper is a thin launcher plus a stdlib-only `scripts/sdd_ready_lib/` package, locked by subprocess contract tests and no-network CI.

## Evidence

- Cargo report: `docs/pilot-cargo-report.md`
- Historical calibration: `docs/historical-calibration-report.md` (design-final §9 metrics in §5c)
- Refresh/audit evidence: `docs/validation-evidence-0.3.0.md`; raw runs at `E:\Temp\opencode\sdd-ready-worktrees\validation-09\`
- F4 reference: `E:\Temp\opencode\evaluation\ref-petclinic-pr15.md`
- F4 v1 evaluation: `E:\Temp\opencode\evaluation\eval-petclinic-pr15.md`
- F4 v2 evaluation: `E:\Temp\opencode\evaluation\eval-petclinic-pr15-v2.md`
- F4 v3 final evaluations: `E:\Temp\opencode\evaluation\eval-petclinic-pr15-v3.md` and `eval-petclinic-pr15-v3b.md`
- F4 v1/v2/v3 reports: `E:\Temp\opencode\evaluation\b-remote-auth-v{1,2,3}-READINESS.md`
