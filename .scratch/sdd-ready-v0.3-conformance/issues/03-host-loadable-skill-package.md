# 03: Host-loadable skill package

**What to build:** A strict Agent Skills host can load the skill. The frontmatter is valid YAML, the description front-loads the readiness/bootstrap/refresh/assess triggers and states what the skill is not for, and the installed package contains only the readiness-gate skill, not downstream PR material. License and Codex install path are documented.

**Blocked by:** 01

**Status:** resolved

- [ ] Frontmatter parses as YAML, contains only spec-allowed fields, and the skill name matches its directory.
- [ ] `skills-ref validate` passes in CI.
- [ ] The description is imperative, front-loads the intended use cases, includes positive and negative trigger boundaries, and stays within 1,024 characters.
- [ ] One OpenCode load smoke and one Claude Code package-validation smoke pass (offline validator; no model call).
- [ ] The installed skill contains no PR or downstream review artifacts.
- [ ] A license file or field is present, and the Codex `.agents/skills` install path is documented.

## Comments

- Branch `ticket/03-host-loadable-skill-package`; implementation commits `ac0d4f5` and `e168330`; integration tip `a131656` merged in `f6ed79f` (no conflicts). This ticket did not merge into `integration/`; the merger owns that step.
- Frontmatter: `description` is a `>-` folded scalar (789 characters, imperative, positive and negative triggers); only `name`, `description`, `compatibility`, `license`, and `metadata` are present; `name: sdd-ready`; `metadata.version: "0.3.0"` is a string; `license: UNLICENSED` records the user's proprietary/no-grant decision. No MIT/Apache text and no license file were added.
- Packaging: `sdd-ready/downstream/` moved to `docs/downstream/`. The package test rejects `downstream`, `pr-packet`, `review-packet`, and `context-pack` paths; the copied-package test keeps required files, runs `sdd_ready.py --help` with its `sdd_ready_lib/` sibling, and keeps relative Markdown links inside the installed package.
- Install docs: OpenCode, Claude Code, and Codex `.agents/skills/sdd-ready/` project/user paths are in both READMEs. Codex had no local CLI for a runtime smoke.
- CI: new `.github/workflows/skill-package.yml` installs pinned `skills-ref==0.1.1` on Python 3.12, runs the reference validator, the package tests, and a downstream-artifact scan. The ticket 02 fixture matrix is untouched.
- Verification: `python -m unittest discover -s tests -v` — 77 tests pass (1 validator skip when absent); `agentskills validate ./sdd-ready` (skills-ref 0.1.1 console name) — `Valid skill: sdd-ready`; `python tests/host_smoke.py claude` — `Validation passed` on Claude Code 2.1.173; `python tests/host_smoke.py opencode` — HTTP 204 activation on OpenCode 2.4.2.
- Claude print-mode invocation was blocked by `402 insufficient balance`, so **no Claude model-call smoke was run**. The verification is the offline `claude plugin validate --strict` check, which parses the skill and fails on deliberately broken YAML; that proves package parse/validation, not model activation. OpenCode's `/api/skill` list returned empty for project-local skills on 2.4.2, but the activation endpoint proved discovery and load.
- Details and manual commands: `docs/host-loadability.md`.
- Merger: merged into `integration/sdd-ready-v0.3-conformance` as `c04e938` (`merge: ticket 03 host-loadable skill package`, no conflicts). Full harness on the integration branch: 77 tests pass, 1 skipped (`skills-ref`/`agentskills` not installed locally). Packaging re-verified: YAML frontmatter with `license: UNLICENSED`; `sdd-ready/downstream/` gone and `docs/downstream/` present; no `pr-packet`/`review-packet`/`context-pack` inside `sdd-ready/`; a copied install runs `--help` with its `sdd_ready_lib/` sibling. Summary: the skill package is host-loadable, spec-shaped, license-stated, and free of downstream PR material.
