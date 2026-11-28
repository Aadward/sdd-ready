# Host loadability

Packaging has two separate gates:

1. **Spec shape** — `skills-ref` validates the frontmatter, name, directory
   match, description length, and allowed fields.
2. **Host discovery** — a real host CLI finds the installed package and loads
   its body. Permissive hosts can load a file that strict YAML rejects, so both
   gates matter.

The installable unit is the whole `sdd-ready/` directory. Copying only
`SKILL.md` is not enough: `references/`, `assets/templates/`, and
`scripts/sdd_ready.py` plus `scripts/sdd_ready_lib/` must arrive together.

## Automated package checks

```bash
python -m unittest discover -s tests -p "test_skill_package.py" -v
python -m unittest discover -s tests -v
```

`test_skill_package.py` copies `sdd-ready/` to a temporary directory and checks
that the copy keeps its required files, still has a valid frontmatter shape,
runs `scripts/sdd_ready.py --help` with its sibling `sdd_ready_lib/` package,
contains no downstream/PR artifacts, and has no relative Markdown links that
escape the installed directory.

## Reference validator

Python 3.11+ is required.

```bash
python -m pip install "skills-ref==0.1.1" pyyaml
skills-ref validate ./sdd-ready    # if this CLI name is installed
agentskills validate ./sdd-ready   # skills-ref 0.1.1 console command
```

Expected output: `Valid skill: sdd-ready`.

CI runs this in the separate [`skill-package` workflow](../.github/workflows/skill-package.yml)
on Python 3.12, then runs the package tests and an explicit downstream-artifact
scan. The fixture-harness matrix stays standard-library-only.

## Host smokes

Both commands copy the package to a temporary directory and remove it
afterwards. They are manual/local only: CI does not install host CLIs.

```bash
python tests/host_smoke.py claude

# OpenCode on Windows: point at the desktop CLI when opencode is not on PATH.
$env:OPENCODE_BIN = "$env:APPDATA\ai.opencode.desktop\cli\<version>\opencode-cli.exe"
python tests/host_smoke.py opencode
```

- **Claude Code** uses its offline plugin validator, without a model call:
  wrap the package in a temporary plugin (`.claude-plugin/plugin.json` +
  `skills/sdd-ready/`) and run `claude plugin validate <temp> --strict`.
  Expect `Validation passed`. A copy with broken frontmatter fails under
  `--strict`.
- **OpenCode** starts `opencode serve` on localhost with a fixed Basic-auth
  password, creates a session, and activates `sdd-ready` through
  `POST /api/experimental/session/<id>/skill`. A 2xx response means the skill
  was discovered and its body loaded.

Manual TUI fallback:

```text
OpenCode:     copy to .opencode/skills/sdd-ready/, run `opencode`, prompt `@sdd-ready ...`
Claude Code:  copy to .claude/skills/sdd-ready/, run `claude`, prompt `/sdd-ready ...`
Codex:        copy to .agents/skills/sdd-ready/ and ask for a readiness assessment
```

Codex was not available as a local CLI for a smoke. Its install path is
documented in both READMEs, and it reads the same spec-validated `name` and
`description` fields.

## Local result (2026-11-28)

- `agentskills validate ./sdd-ready` (`skills-ref` 0.1.1): **Valid skill**.
- Claude Code 2.1.173 `plugin validate --strict`: **Validation passed**; a
  deliberately broken YAML copy failed, proving the skill is actually parsed.
- OpenCode 2.4.2 desktop CLI: skill activation returned **HTTP 204**.
- OpenCode also advertised this package through the live skill list while it
  was installed globally; the exact new description appeared in the host
  update.

A Claude Code print-mode model call was not used as the smoke: the local
account returned `402 insufficient balance`. **No Claude model-call smoke was
performed, and none should be cited.** The offline plugin validator parses and
validates the package before any model call, which is the package-load behavior
this ticket checks; it does not prove model activation or trigger selection.

## What the smokes do not cover

- Trigger evaluation (whether the description fires on the right requests) is
  a separate spec and is not measured here.
- Codex runtime loading was not exercised locally.
- A permissive host loading the file does not prove strict YAML validity; only
  `skills-ref`/Claude's validator plus the package tests do.
