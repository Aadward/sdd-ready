# 02: CLI modularization + command contract

**What to build:** The helper keeps its current commands and output behavior, but becomes a set of maintainable modules within its 800-line budget. Its command-line contract is locked by tests: `--help`, `--json`, `--dry-run`, stderr diagnostics, exit codes, and the standard-library-only/no-network guarantee.

**Blocked by:** 01

**Status:** resolved

- [x] `inventory`, `check`, and `manifest` behavior is unchanged on the existing fixtures.
- [x] `--help`, `--json`, `--dry-run`, stderr diagnostics, and exit codes are covered by tests.
- [x] The helper is within the 800-line budget, or carries a written, reviewed exemption with a concrete rationale.
- [x] Modules are split where needed without changing the public CLI.
- [x] CI proves the helper is standard-library-only and makes no network calls.
- [x] Any intentional output change is documented and reflected in the fixture expectations.

## Comments

- Branch `ticket/02-cli-modularization-contract`; implementation commit `3efcc67`.
- Structure: `sdd-ready/scripts/sdd_ready.py` is a 17-line launcher; implementation lives in `scripts/sdd_ready_lib/` (`constants`, `output`, `fsutil`, `frontmatter`, `evidence`, `inventory`, `java_inventory`, `markdown`, `feature_reports`, `readiness`, `checks`, `cli`). Largest module is `checks.py` at 187 lines; total helper code is ~1,080 lines. The per-file 800-line interpretation and rationale are recorded in `docs/adr/0001-helper-cli-modules.md`; re-review if any module exceeds 300 lines or subcommands exceed five.
- CLI change: `manifest --dry-run` is additive, mutually exclusive with `--write`, creates no manifest, and keeps `written: false` in JSON. `--help` and both READMEs document it.
- Tests: `python -m unittest discover -s tests -v` — 62 tests, all pass. `python -m compileall -q sdd-ready/scripts` — pass. `python sdd-ready/scripts/sdd_ready.py check --root tests/fixtures/clean` — exit 0, 0 errors, 0 warnings.
- Contract coverage: help/version and usage errors, root-not-a-directory, exact JSON key sets, clean/stale/feature-report fixtures, warning order, manifest new/stale/fresh/removed and `--write`, dry-run and dry-run/write conflict, import smoke with `-S`, copied-skill run from a path with spaces and non-ASCII, AST stdlib import scan, and a runtime no-network audit hook for all three commands.
- Behavior proof: a differential run of the pre-refactor script from `HEAD` versus the new launcher on all four fixtures (human, JSON, strict, allow-missing, manifest write) produced identical output after normalizing only `generated_at` and temp paths.
- Integration: `integration/sdd-ready-v0.3-conformance` at `02d9cff` was merged before reporting; it was already an ancestor, so `git merge` reported “Already up to date.”
- Merge into `integration/sdd-ready-v0.3-conformance`: `bb4717a` (`--no-ff`, no conflicts). Post-merge harness: 62 tests pass; `compileall` clean; `check` on `tests/fixtures/clean` exits 0 with 0 errors/0 warnings; `manifest --dry-run` exits 0 and writes nothing; a 32-case differential run against the pre-refactor script (all fixtures, human/JSON/strict) matched exactly after normalizing timestamps and paths.
- One-line summary: CLI modularization merged with commands and JSON shapes unchanged; only additive change is `manifest --dry-run`.
