# 04: Per-context readiness contract

**What to build:** A multi-context repository can produce per-context readiness scores without a misleading global score. The default readiness output supports both an index of per-context sections and per-context files, and the checker accepts both layouts.

**Blocked by:** 02

**Status:** ready-for-agent

- [ ] The default readiness template documents both supported layouts: one index with per-context sections, or one file per context.
- [ ] `check` accepts both layouts and rejects a single global score for a multi-context fixture.
- [ ] A two-context fixture produces two independent levels, score tables, and gap lists.
- [ ] Existing single-context fixtures still pass unchanged.
- [ ] The per-context contract is documented in the readiness reference.
