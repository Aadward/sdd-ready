# 01: Verification seam + CI

**What to build:** A fixture-driven end-to-end test harness that exercises the helper CLI's `inventory`, `check`, and `manifest` commands against representative repositories, and a CI workflow that runs it on every change. This is the single test seam for all later tickets.

**Blocked by:** None (can start immediately)

**Status:** ready-for-agent

- [ ] CI runs the helper against at least a clean fixture, a stale-evidence fixture, and a feature-report fixture.
- [ ] The harness asserts exit codes, JSON output shape, and key human-readable errors and warnings.
- [ ] A new fixture can be added without changing the runner's core.
- [ ] The harness runs without network access and without third-party packages.
- [ ] No production behavior changes in this ticket.
