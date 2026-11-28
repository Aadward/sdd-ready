# 09: Validation evidence + refresh/audit

**What to build:** The design-final validation metrics are measured, and refresh and audit are proven end to end rather than only described.

**Blocked by:** 01, 02, 03, 04, 05, 06, 07, 08

**Status:** ready-for-agent

- [ ] The historical report records false-gap rate, time-to-assess, and A-to-B reassessment success for F1–F4.
- [ ] A real refresh run detects changed sources and updates only the affected documents; a no-op refresh produces no diff.
- [ ] An audit run samples claims across the context layer and reports gaps without editing project docs.
- [ ] Metrics, commands, dates, and evidence locations are recorded without adding PR or implementation metrics.
- [ ] The validation run does not claim L3 unless the readiness gate is actually met.
