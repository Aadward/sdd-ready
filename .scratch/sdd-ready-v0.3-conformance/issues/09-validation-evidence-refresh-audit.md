# 09: Validation evidence + refresh/audit

**What to build:** The design-final validation metrics are measured where a real experiment exists; metrics without an experiment are recorded as N/A with a reason. Refresh and audit are proven end to end rather than only described.

**Blocked by:** 01, 02, 03, 04, 05, 06, 07, 08

**Status:** resolved

- [x] The historical report records the false-gap rate; time-to-assess and A-to-B reassessment are marked N/A with reasons (no persisted timings; no reassessment experiment).
- [x] A real refresh run detects changed sources and updates only the affected documents; a no-op refresh produces no diff.
- [x] An audit run samples claims across the context layer and reports gaps without editing project docs.
- [x] Metrics, commands, dates, and evidence locations are recorded without adding PR or implementation metrics.
- [x] The validation run does not claim L3 unless the readiness gate is actually met.

## Comments

- Merge: `ticket/09-validation-evidence-refresh-audit` merged into `integration/sdd-ready-v0.3-conformance` as merge commit `2f9291a25cc2ac2f648e0d5a968daf2a045065a4` (`merge: ticket 09 validation evidence and refresh audit`); no conflicts.
- Tests: `python -m unittest discover -s tests -v` ran 175 tests, 174 passed, 1 skipped (`skills-ref`/`agentskills` validator not installed); `python -m compileall -q sdd-ready/scripts` clean; `check --root tests/fixtures/clean` returned 0 errors/0 warnings.
- Evidence: `docs/validation-evidence-0.3.0.md` exists with all 6 relative links resolving; `docs/historical-calibration-report.md` §5c records false-gap rate (13.6% strict / 18.2% weighted), time-to-assess N/A, and A→B reassessment N/A; no PR or implementation metrics were added; no secret or customer data found in the new document.
- Metric status: ticket 09 actually measured the false-gap rate. The historical time-to-assess row is N/A because no timestamps were persisted; ticket 10 later added approximate harness timings for the final B runs. A→B reassessment remains N/A because no reassessment experiment exists. These N/A rows are the contract, not a claim that every §9 metric was measured.
- One-line summary: refresh (changed and no-op) and claim audit are proven end to end with recorded evidence, the design-final §9 metrics are documented with explicit N/A reasons, and the run explicitly does not claim L3.
