# 03: Host-loadable skill package

**What to build:** A strict Agent Skills host can load the skill. The frontmatter is valid YAML, the description front-loads the readiness/bootstrap/refresh/assess triggers and states what the skill is not for, and the installed package contains only the readiness-gate skill, not downstream PR material. License and Codex install path are documented.

**Blocked by:** 01

**Status:** ready-for-agent

- [ ] Frontmatter parses as YAML, contains only spec-allowed fields, and the skill name matches its directory.
- [ ] `skills-ref validate` passes in CI.
- [ ] The description is imperative, front-loads the intended use cases, includes positive and negative trigger boundaries, and stays within 1,024 characters.
- [ ] One OpenCode load smoke and one Claude Code load smoke pass.
- [ ] The installed skill contains no PR or downstream review artifacts.
- [ ] A license file or field is present, and the Codex `.agents/skills` install path is documented.
