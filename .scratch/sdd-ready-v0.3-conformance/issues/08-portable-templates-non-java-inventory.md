# 08: Portable templates + non-Java inventory

**What to build:** A non-Java or small repository gets a useful readiness report without Java-specific false warnings. Both supported domain-doc layouts work, anchor checking covers common languages, and inventory detects build/test commands beyond Java and Node.

**Blocked by:** 02, 04, 06

**Status:** resolved

- [x] Core templates use language-neutral source and test defaults; Java-specific globs live in the Java adapter.
- [x] `DOMAIN.md` and `docs/domain/*.md` both work without zero-match warnings when either valid layout is used.
- [x] The anchor checker recognizes common non-Java extensions.
- [x] Inventory detects build and test commands for Python, Rust, and Go manifests.
- [x] A non-Java fixture passes `check` without false source-pattern warnings.
- [x] The existing single-context and multi-context fixtures still pass.

## Comments

- Branch: `ticket/08-portable-templates-non-java-inventory`; implementation commit `85a8fab` (`feat: make templates portable and inventory non-Java manifests`). Integration tip `545e419` (ticket 07 merge verification) was merged before reporting as `761d22a` (`Auto-merging sdd-ready/references/java.md`, no conflicts).
- Tests: `python -m unittest discover -s tests -v` — 164 tests ran, 163 passed, 1 skipped (`skills-ref`/`agentskills` validator not installed). `python -m compileall -q sdd-ready/scripts` clean.
- Templates: `DOMAIN.md`, `FEATURE_READINESS.md`, `QUALITY.md`, and `READINESS.md` now default to `src/**` and `tests/**`. `AGENTS.md` uses a neutral repo map; `PROJECT.md`, `ARCHITECTURE.md`, and `QUALITY.md` no longer cite `pom.xml`, `build.gradle`, `mvnw`, or `gradlew`. Java globs (`src/main/java/**`, `src/main/resources/**`, `src/main/webapp/**`, `src/test/java/**`, `src/test/resources/**`) and build files are documented under Inventory in `references/java.md` without adding or reordering H2 headings, so ticket 07's TOC lint stays green.
- Domain layouts: `DOMAIN_DOC`/`DOMAIN_DIR` constants define the two canonical layouts. `domain_layout_alternative()` in `evidence.py` suppresses a zero-match for the other layout in both readiness source warnings and feature-report provenance errors. A concrete missing file under an active split layout still receives the normal zero-match diagnostic.
- Anchors: `ANCHOR_RE` now accepts Python, Go, Rust, C#, Ruby, PHP, Swift, Scala, C/C++, shell/PowerShell, Elixir, Clojure, Haskell, Dart, Vue, Svelte, JSON, and TOML in addition to the existing Java/Kotlin/XML/YAML/properties/XHTML/JS/TS/SQL/Gradle extensions. Package-relative resolution also searches `src`, `lib`, `app`, `pkg`, `internal`, `cmd`, `test(s)`, `spec(s)`, and `__tests__` before falling back.
- Inventory: `commands` keeps `package_scripts`/`make_targets` and adds `python`, `rust`, and `go` entries shaped as `{manifest, build: {command, confidence, caveat}, test: {command, confidence, caveat}}`. Rust (`cargo build`, `cargo test`) and Go (`go build ./...`, `go test ./...`) are declared by `Cargo.toml`/`go.mod`. Python reads `pyproject.toml`, `setup.cfg`, `setup.py`, `Pipfile`, or `requirements.txt`: pytest configuration declares `python -m pytest`, a listed pytest dependency or a test directory yields a caveated candidate, and PEP 517/setup metadata yields a caveated `python -m build`. No project command is executed.
- Fixtures: `non-java-python` is a complete Python repo using `docs/domain/greeting.md`, `src/**`, `tests/**`, and `pyproject.toml`; `check` exits 0 with 0 errors/0 warnings and no `src/main`/`src/test` text. `domain-single` uses `docs/DOMAIN.md` while readiness and feature-report sources cite `docs/domain/**`; both `check` and `check --strict` exit 0 cleanly. `inventory-non-java` proves Python/Rust/Go command detection; `inventory-python-requirements` proves candidate caveats; `anchor-languages` proves resolution and missing-anchor warnings across all required extensions.
- Check commands: `python sdd-ready/scripts/sdd_ready.py check --root tests/fixtures/non-java-python` and `... --root tests/fixtures/domain-single` both report 0 errors, 0 warnings.
- One-line summary: templates are language-neutral, both domain layouts are accepted end to end, anchors cover common non-Java languages, and inventory reports Python/Rust/Go commands with explicit confidence and caveats.
- Risks: `references/artifact-spec.md`, `feature-readiness.md`, `refresh.md`, and `question-protocol.md` still contain Java-flavoured examples. They were left untouched because ticket 07 owns reference restructuring; the canonical `docs/DOMAIN.md` / `docs/domain/<context>.md` rule remains in `artifact-spec.md`, and Java examples now have a single adapter home in `java.md`.
