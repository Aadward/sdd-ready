# CLI fixture harness

End-to-end tests for `sdd-ready/scripts/sdd_ready.py`. The helper is invoked
as a subprocess, so the harness observes the same interface users and CI see:
exit codes, stdout/stderr text, JSON output, and file effects.

## Run

```bash
python -m unittest discover -s tests -v
```

Requires Python 3.9+ and uses only the standard library. The harness makes no
network calls.

`test_cli_contract.py` is the subprocess-level contract suite: help/version and
usage errors, root-not-a-directory errors, exact JSON key sets, selected human
output and warning order, manifest new/stale/fresh/removed states and
`--write`, `manifest --dry-run` and its conflict with `--write`, and an import
smoke plus copied-skill run. `test_script_hygiene.py` proves the helper imports
only the standard library and that `inventory`, `check`, and `manifest` run
with network audit events blocked.

`test_docs_consistency.py` is the executable single-source-of-truth contract
for the active documentation: UNKNOWNS capacity (30 open / 160 lines), AUTONOMY
ownership, B's framework boundary, optional REQUEST provenance, version
references, the L3 ARCHITECTURE/DECISIONS and zero-false-READY rules, refresh
question defaults, size budgets, portable language-neutral templates, and
template placeholders. It scans an
explicit allowlist of active skill/reference/template/README files. Historical
design docs, changelogs, pilot/calibration reports, and `tests/fixtures/**` are
excluded because they intentionally preserve old values; the historical design
docs are checked only for an explicit `0.3.0` banner.

`test_doc_navigation.py` is the navigation and dedup contract: every reference
longer than 100 lines has a complete table of contents, every reference has one
tagged "Read when" pointer in `SKILL.md`, the main skill stays inside the
300-line / 2.5k-token split trigger, and reference rule bodies are not copied
back into the main skill. It uses an explicit reference allowlist and a
fence-aware heading parser, so headings inside examples are ignored. Token
counts use `ceil(characters / 4)` as a documented stdlib-only approximation.

## Host loadability

`test_skill_package.py` covers the installable package: copied-package
invariants, frontmatter shape, absence of downstream/PR artifacts, and
link containment. The real-host checks are manual because they need the host
CLIs:

```bash
python tests/host_smoke.py claude
python tests/host_smoke.py opencode
```

See [`../docs/host-loadability.md`](../docs/host-loadability.md) for the
reference-validator command, the OpenCode `OPENCODE_BIN` setting, and the
latest local results. `host_smoke.py` is intentionally not named `test_*`, so
`unittest discover` does not run it or depend on a host install.

## Fixtures

Every directory under `tests/fixtures` with a `fixture.json` descriptor is
discovered automatically. Each case becomes one unittest method; adding a
fixture does not require changing `fixture_runner.py` or `test_cli_fixtures.py`.

Current fixtures:

| Fixture | Proves |
|---|---|
| `clean` | `check` is clean, `inventory` and `manifest` report expected shapes, `manifest --write` resets freshness |
| `stale` | a source change after `manifest --write` is reported as stale evidence |
| `feature-report` | a valid feature report passes; menu verdicts and missing score/assumptions/gaps sections are hard errors |
| `feature-report-gated` | both conditional gates pass with all rows filled; reordered columns parse by header; feature reports stay out of the manifest |
| `feature-report-bad-schema` | missing/duplicate/extra score rows, scores outside 0–2, missing tables or header lines, empty/placeholder cells, and bad table headers all fail |
| `feature-report-bad-gates` | an invoked contract/security gate with a missing row or empty decision cell fails |
| `feature-report-bad-provenance` | zero-match, unresolved, docs-only, and missing sources fail; Verification=2 without a test source is a hard error |
| `feature-report-optional-sources` | merged `docs/ARCHITECTURE.md` / `docs/DECISIONS.md` may zero-match; a non-optional missing source still fails; a legitimate `NOT_READY` report with Verification=1 and no test source still passes |
| `missing-required-doc` | a missing required doc is a hard error (exit 1) and appears as `removed` in the manifest |
| `readiness-multi-index` | a multi-context index with per-context H2 sections is clean, including a >100-line file whose sections stay within budget |
| `readiness-multi-missing-context` | a context section without its own score table is a hard error |
| `readiness-multi-global-score` | a multi-context report with a global `Level:` or score table is a hard error |
| `readiness-split` | an index plus one complete readiness report per context is clean and visible to `manifest` |
| `readiness-split-unindexed` | a context report missing from `sdd.contexts` is a hard error |
| `non-java-python` | a complete Python repo using `docs/domain/*.md`, `src/**`, and `tests/**` passes without Java-specific or alternate-domain-layout warnings |
| `domain-single` | a small repo using `docs/DOMAIN.md` accepts a source list that cites the alternative `docs/domain/**` layout |
| `inventory-non-java` | inventory reports Python, Rust, and Go build/test commands from their manifests |
| `inventory-python-requirements` | a requirements-only Python repo reports candidate commands with caveats |
| `anchor-languages` | code anchors in Python, Go, Rust, C#, Ruby, PHP, JS/TS, and SQL resolve, while missing anchors with those extensions still warn |

## Adding a fixture

1. Create `tests/fixtures/<name>/` as a tiny self-contained repository.
2. Add a `fixture.json` with `cases` and `steps`.
3. Run the command above.

A step supports:

- `argv`: helper arguments; `{root}` expands to the fixture root.
- `expect.returncode`: expected exit code (default `0`).
- `expect.stdout_contains` / `stdout_not_contains`: literal text checks.
- `expect.stderr_contains` / `stderr_not_contains`: literal text checks.
- `expect.files_exist`: paths that must exist after the command.
- `expect.json.required_keys`: required top-level JSON keys.
- `expect.json.assertions`: `{path, op, value}` checks. Supported ops:
  `equals`, `not_equals`, `contains`, `not_contains`, `length_equals`, and
  `type`.

Set `"copy_fixture": true` on a case that writes files, so it runs against a
temporary copy and never mutates the committed fixture.

`manifest --dry-run` is an explicit no-write mode and is tested in the contract
suite. New manifest state transitions that need file mutation are easier to
express there than in a committed fixture descriptor.

Fixtures are marked `-text` in the root `.gitattributes`. Their committed
manifests hash the files, so line-ending conversion would make the `clean`
fixture fail on a different platform.
