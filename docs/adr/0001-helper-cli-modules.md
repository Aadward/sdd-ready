# ADR 0001: Helper CLI modules and the 800-line budget

Status: accepted
Date: 2026-11-28

## Context

`design-final.md` §8 triggers a script split when a script exceeds 800 lines.
The helper used to be one `sdd-ready/scripts/sdd_ready.py` file of about 1,080
physical lines, so the trigger applied. The documented invocation path must
stay `python <skill-dir>/scripts/sdd_ready.py ...`, the skill directory must
remain self-contained and copyable, and tickets 04/05/08 will add validation
work that should not land in one growing orchestration file.

## Decision

- Keep `sdd-ready/scripts/sdd_ready.py` as a thin, documented launcher.
- Put the implementation in the sibling `sdd_ready_lib/` package. Modules
  follow the dependency direction recorded in ticket 02: constants/output/fs
  helpers at the bottom, shared report-schema helpers beside the report
  validators, feature/Java adapters beside the orchestrators, and `cli.py` as
  the only module that wires handlers to `argparse`.
- Treat the 800-line trigger as a **per-file** complexity trigger. The largest
  module is `feature_reports.py` at 274 lines instead of a 1,080-line script.
- The `sdd_ready_lib/` package totals 2,491 physical lines across 17 modules.
  That is intentional: `check` implements three independent structural check
  families (docs/Markdown, secrets/unknowns, feature reports) plus manifest
  freshness. The report validators also share one section/table/score vocabulary
  (`report_schema.py`) rather than duplicating it, and the two former
  monoliths are split into `readiness`/`readiness_report` and
  `feature_reports`/`feature_provenance`/`feature_gates`. Deleting checks to
  reach 800 total lines would remove coverage that tickets 04, 05, and 08
  require.
- Re-review this decision if the CLI grows beyond five subcommands, any module
  grows beyond 300 lines, or the package total exceeds 3,000 physical lines.

The public command contract is unchanged. `manifest` gained the additive
`--dry-run` flag, which is the explicit spelling of the existing no-write
default and is mutually exclusive with `--write`.

## Consequences

- Copying the skill must include `scripts/sdd_ready_lib/`; a copy-and-run test
  enforces that packaging seam.
- The helper remains standard-library only and makes no network calls. CI
  checks both properties; `subprocess` remains allowed for `git rev-parse`.
- The package layout gives later tickets a single seam for readiness,
  feature-report, and Java-inventory changes instead of one large file.
