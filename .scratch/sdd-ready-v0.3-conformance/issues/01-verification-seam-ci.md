# 01: Verification seam + CI

**What to build:** A fixture-driven end-to-end test harness that exercises the helper CLI's `inventory`, `check`, and `manifest` commands against representative repositories, and a CI workflow that runs it on every change. This is the single test seam for all later tickets.

**Blocked by:** None (can start immediately)

**Status:** resolved

- [ ] CI runs the helper against at least a clean fixture, a stale-evidence fixture, and a feature-report fixture.
- [ ] The harness asserts exit codes, JSON output shape, and key human-readable errors and warnings.
- [ ] A new fixture can be added without changing the runner's core.
- [ ] The harness runs without network access and without third-party packages.
- [ ] No production behavior changes in this ticket.

## Comments

- Merged `ticket/01-verification-seam-ci` into `integration/sdd-ready-v0.3-conformance` as merge commit `d817a5f0d6c905c90d3778f1e95a5fa464aed66d` (no conflicts).
- Harness: `python -m unittest discover -s tests -v` — 20 tests, all pass. `python sdd-ready/scripts/sdd_ready.py check --root tests/fixtures/clean` — exit 0, 0 errors, 0 warnings.
- Summary: added the fixture-driven CLI harness (clean, stale, feature-report, missing-required-doc) and CI workflow; `sdd-ready/scripts/sdd_ready.py` is byte-identical to the pre-merge integration branch (blob `dc48442b2519f3de1007b23565b4c0ce6b07bde6`), so production behavior is unchanged.
