# 10: Final-skill calibration rerun

**What to build:** F1–F4 are rerun against the final 0.3.0 skill, so the calibration report is not a mix of v1, v2, v3, and v4 results. The final verdict, recall, false-READY, and over-blocking claims are reproducible from one skill version.

**Blocked by:** 09

**Status:** ready-for-agent

- [ ] All four historical features run against the final 0.3.0 skill on isolated frozen bases.
- [ ] Each report records the skill version, baseline, evaluator or evaluators, critical recall, false READY, and over-blocking.
- [ ] At least a sample is scored by two independent evaluators, or the single-evaluator limitation is stated explicitly.
- [ ] The aggregate table clearly separates the three-feature F1–F3 calibration set from the extra F4 security sample.
- [ ] The final report states whether project L3 is achieved and does not overclaim from B calibration alone.
- [ ] The final calibration is consistent with the design-final validation metrics from ticket 09.
