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
  helpers at the bottom, feature and Java adapters beside the orchestrators,
  and `cli.py` as the only module that wires handlers to `argparse`.
- Treat the 800-line trigger as a **per-file** complexity trigger. The largest
  module is `checks.py` at about 190 lines instead of a 1,080-line script.
- Total helper code stays about 1,080 lines. That is intentional: `check`
  implements three independent structural check families (docs/Markdown,
  secrets/unknowns, feature reports) plus manifest freshness. Deleting checks
  to reach 800 total lines would remove coverage that tickets 04, 05, and 08
  require.
- Re-review this decision if the CLI grows beyond five subcommands or any
  module grows beyond 300 lines.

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
