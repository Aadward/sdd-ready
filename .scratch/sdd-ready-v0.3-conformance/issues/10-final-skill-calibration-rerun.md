# 10: Final-skill calibration rerun

**What to build:** B for F1–F4 is rerun against the final 0.3.0 skill, so the B calibration report is not a mix of v1, v2, v3, and v4 B results. The final verdict, recall, false-READY, and over-blocking claims are reproducible from one B skill version on frozen bases. This is a B-only scope: the A context layers are not rerun on one final skill tree.

**Blocked by:** 09

**Status:** resolved

- [x] B for all four historical features runs against the final 0.3.0 skill on isolated frozen bases; the A layers are pre-final for F1/F3/F4 and refreshed at `addd13a` for F2 (B-only scope).
- [x] Each report records the skill version, baseline, evaluator or evaluators, critical recall, false READY, and over-blocking.
- [x] At least a sample is scored by two independent evaluators, or the single-evaluator limitation is stated explicitly.
- [x] The aggregate table clearly separates the three-feature F1–F3 calibration set from the extra F4 security sample.
- [x] The final report states whether project L3 is achieved and does not overclaim from B calibration alone.
- [x] The final calibration is consistent with the design-final validation metrics from ticket 09.

## Comments

- Final report: `docs/final-calibration-0.3.0.md`.
- Scope: **B-only**. It is not a full final A+B calibration and cannot certify project L3. The report labels this explicitly.
- Frozen skill: 0.3.0, tree `26569313b12fdd5b7142a83971607e0006561ff7acd2109daae3869551608b3e`, source `21fab9d`.
- Key result: **2/3 READY_WITH_ASSUMPTIONS** (F2, F3), **0 false READY**, F1 recall **45.0–52.5%** (below the 80% target), F1–F3 mean **74.0–75.4%**; F4 is a separate extra sample (adjudicated 6.5/9 = 72.2%). E1’s stated 5.5/9 is corrected to its item-sum 6.0/9.
- The `2/3 + 0 false READY` count is met, but **the calibration did not pass** because the critical-recall target is not met. **L3 is not achieved** (static dimensions remain L2; B-only calibration cannot certify L3).
- Limitations: F1/F3/F4 A layers pre-final; F2 A refreshed at `addd13a`; F2/F3 single evaluator; F4 dual + adjudication; static only (no build/test/runtime); A→B reassessment N/A (no experiment).
- Follow-up: investigate the F1 contract/payload recall regression (item 3 `locationCode`/`statusCode`; item 8 snapshot→register race) before claiming the skill is calibration-ready.
- Merge verification: merged to `integration/sdd-ready-v0.3-conformance` as merge commit `1b8eb26`. Full harness `python -m unittest discover -s tests -v` → 187 tests, OK (1 skipped); `compileall` and `check --root tests/fixtures/clean` pass. Final report verified: F1–F3 separate from F4, F1 recall shortfall explicit, 0 false READY, L3 not achieved, calibration not passed.
