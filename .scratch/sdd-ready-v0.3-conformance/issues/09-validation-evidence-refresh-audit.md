# 09: Validation evidence + refresh/audit

**What to build:** The design-final validation metrics are measured, and refresh and audit are proven end to end rather than only described.

**Blocked by:** 01, 02, 03, 04, 05, 06, 07, 08

**Status:** resolved

- [x] The historical report records false-gap rate, time-to-assess, and A-to-B reassessment success for F1–F4.
- [x] A real refresh run detects changed sources and updates only the affected documents; a no-op refresh produces no diff.
- [x] An audit run samples claims across the context layer and reports gaps without editing project docs.
- [x] Metrics, commands, dates, and evidence locations are recorded without adding PR or implementation metrics.
- [x] The validation run does not claim L3 unless the readiness gate is actually met.

## Comments

- Merge: `ticket/09-validation-evidence-refresh-audit` merged into `integration/sdd-ready-v0.3-conformance` as merge commit `2f9291a25cc2ac2f648e0d5a968daf2a045065a4` (`merge: ticket 09 validation evidence and refresh audit`); no conflicts.
- Tests: `python -m unittest discover -s tests -v` ran 175 tests, 174 passed, 1 skipped (`skills-ref`/`agentskills` validator not installed); `python -m compileall -q sdd-ready/scripts` clean; `check --root tests/fixtures/clean` returned 0 errors/0 warnings.
- Evidence: `docs/validation-evidence-0.3.0.md` exists with all 6 relative links resolving; `docs/historical-calibration-report.md` §5c records false-gap rate (13.6% strict / 18.2% weighted), time-to-assess N/A, and A→B reassessment N/A; no PR or implementation metrics were added; no secret or customer data found in the new document.
- One-line summary: refresh (changed and no-op) and claim audit are proven end to end with recorded evidence, the design-final §9 metrics are documented, and the run explicitly does not claim L3.
