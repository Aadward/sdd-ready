# 02: CLI modularization + command contract

**What to build:** The helper keeps its current commands and output behavior, but becomes a set of maintainable modules within its 800-line budget. Its command-line contract is locked by tests: `--help`, `--json`, `--dry-run`, stderr diagnostics, exit codes, and the standard-library-only/no-network guarantee.

**Blocked by:** 01

**Status:** ready-for-agent

- [ ] `inventory`, `check`, and `manifest` behavior is unchanged on the existing fixtures.
- [ ] `--help`, `--json`, `--dry-run`, stderr diagnostics, and exit codes are covered by tests.
- [ ] The helper is within the 800-line budget, or carries a written, reviewed exemption with a concrete rationale.
- [ ] Modules are split where needed without changing the public CLI.
- [ ] CI proves the helper is standard-library-only and makes no network calls.
- [ ] Any intentional output change is documented and reflected in the fixture expectations.
