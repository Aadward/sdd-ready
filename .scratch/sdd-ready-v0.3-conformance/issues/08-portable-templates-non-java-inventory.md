# 08: Portable templates + non-Java inventory

**What to build:** A non-Java or small repository gets a useful readiness report without Java-specific false warnings. Both supported domain-doc layouts work, anchor checking covers common languages, and inventory detects build/test commands beyond Java and Node.

**Blocked by:** 02, 04, 06

**Status:** ready-for-agent

- [ ] Core templates use language-neutral source and test defaults; Java-specific globs live in the Java adapter.
- [ ] `DOMAIN.md` and `docs/domain/*.md` both work without zero-match warnings when either valid layout is used.
- [ ] The anchor checker recognizes common non-Java extensions.
- [ ] Inventory detects build and test commands for Python, Rust, and Go manifests.
- [ ] A non-Java fixture passes `check` without false source-pattern warnings.
- [ ] The existing single-context and multi-context fixtures still pass.
