# 05: Feature report contract

**What to build:** A feature readiness report cannot pass with empty scores, missing assumptions or gaps, missing applicable contract/security gate rows, or missing code/test provenance. Feature-report freshness is an explicit contract rather than an implicit omission.

**Blocked by:** 02, 04

**Status:** ready-for-agent

- [ ] `check` enforces five dimension rows, 0–2 scores, an assumptions table, a gaps table, and a scope/non-goal check for every feature report.
- [ ] Applicable contract and security gate rows are required; a report that invokes a gate but omits its decisions fails.
- [ ] Feature reports must cite code/test sources, and unresolved or zero-match source patterns are rejected.
- [ ] Verdict and level menu placeholders containing `/`, `|`, or angle brackets are rejected.
- [ ] Feature-report freshness is either included in the manifest with its own mode, or explicitly point-in-time with source-existence checks; the chosen behavior is documented and tested.
- [ ] Bad and good fixtures prove failure and pass, and existing valid reports still pass.
