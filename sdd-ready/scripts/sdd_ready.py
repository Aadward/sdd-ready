#!/usr/bin/env python3
"""sdd-ready helper: inventory, check, manifest.

Standard library only. No network, no project scripts, no third-party packages.

Usage:
  python sdd_ready.py inventory --root .
  python sdd_ready.py check --root .
  python sdd_ready.py manifest --root . --write
"""
from __future__ import annotations

import argparse
import glob
import hashlib
import json
import os
import re
import subprocess
import sys
from datetime import datetime, timezone
from pathlib import Path
from typing import Dict, Iterable, List, Optional, Sequence, Set, Tuple

try:
    sys.stdout.reconfigure(encoding="utf-8")
except Exception:
    pass

SKIP_DIRS = {
    ".git", ".hg", ".svn", "node_modules", "vendor", "dist", "build", "out",
    ".next", ".nuxt", ".venv", "venv", "env", "__pycache__", "target",
    "coverage", ".idea", ".vscode", ".tox", ".mypy_cache", ".pytest_cache",
    ".ruff_cache", ".cache", "Pods", "DerivedData",
}

LANG_BY_EXT = {
    ".py": "Python", ".pyi": "Python",
    ".ts": "TypeScript", ".tsx": "TypeScript",
    ".js": "JavaScript", ".jsx": "JavaScript", ".mjs": "JavaScript", ".cjs": "JavaScript",
    ".go": "Go", ".rs": "Rust", ".java": "Java", ".kt": "Kotlin", ".kts": "Kotlin",
    ".cs": "C#", ".rb": "Ruby", ".php": "PHP", ".swift": "Swift",
    ".c": "C", ".h": "C/C++", ".cc": "C++", ".cpp": "C++", ".hpp": "C++",
    ".scala": "Scala", ".sh": "Shell", ".ps1": "PowerShell", ".sql": "SQL",
    ".md": "Markdown", ".vue": "Vue", ".svelte": "Svelte", ".dart": "Dart",
    ".ex": "Elixir", ".exs": "Elixir", ".clj": "Clojure", ".hs": "Haskell",
}

MANIFEST_FILES = [
    "package.json", "pnpm-lock.yaml", "yarn.lock", "package-lock.json",
    "pyproject.toml", "requirements.txt", "setup.py", "setup.cfg", "Pipfile",
    "go.mod", "go.sum", "Cargo.toml", "Cargo.lock", "pom.xml",
    "build.gradle", "build.gradle.kts", "settings.gradle", "settings.gradle.kts",
    "Gemfile", "composer.json", "mix.exs", "pubspec.yaml", "Makefile", "justfile",
    "Dockerfile", "docker-compose.yml", "docker-compose.yaml",
]

JAVA_BUILD_FILES = [
    "pom.xml", "build.gradle", "build.gradle.kts", "settings.gradle", "settings.gradle.kts",
    "gradle/libs.versions.toml",
]
JAVA_WRAPPERS = ["mvnw", "mvnw.cmd", "gradlew", "gradlew.bat"]

REQUIRED_DOCS = [
    "AGENTS.md",
    "docs/PROJECT.md",
    "docs/GLOSSARY.md",
    "docs/sdd/UNKNOWNS.md",
    "docs/sdd/AUTONOMY.md",
    "docs/QUALITY.md",
    "docs/INDEX.md",
    "docs/sdd/READINESS.md",
]

OPTIONAL_DOCS = ["docs/ARCHITECTURE.md", "docs/DECISIONS.md"]

BUDGETS = {
    "AGENTS.md": 150,
    "docs/PROJECT.md": 150,
    "docs/DOMAIN.md": 300,
    "docs/ARCHITECTURE.md": 250,
    "docs/GLOSSARY.md": 200,
    "docs/QUALITY.md": 150,
    "docs/INDEX.md": 200,
    "docs/sdd/UNKNOWNS.md": 160,
    "docs/sdd/AUTONOMY.md": 100,
    "docs/sdd/READINESS.md": 100,
}

HARD_SECRETS = [
    ("private key", re.compile(r"-----BEGIN (?:RSA |EC |OPENSSH |DSA )?PRIVATE KEY-----")),
    ("AWS access key", re.compile(r"\bAKIA[0-9A-Z]{16}\b")),
    ("GitHub token", re.compile(r"\bgh[pousr]_[A-Za-z0-9]{20,}\b")),
    ("Slack token", re.compile(r"\bxox[baprs]-[A-Za-z0-9-]{10,}\b")),
]

SOFT_SECRETS = [
    (
        "possible secret assignment",
        re.compile(
            r"(?i)\b(api[_-]?key|secret|token|password|passwd)\b\s*[:=]\s*['\"][^'\"\s]{12,}['\"]"
        ),
    ),
]

EVIDENCE_EXCLUDE = {
    "docs/sdd/manifest.json",
    "docs/sdd/refresh-log.md",
    "docs/sdd/STATE.md",
}

PLACEHOLDER_RE = re.compile(r"\b(TODO|TBD|FIXME)\b|待补充|待确认")
LINK_RE = re.compile(r"!?\[[^\]]*\]\(([^)]+)\)")
HEADING_RE = re.compile(r"^(#{1,6})\s+(.+?)\s*$", re.MULTILINE)


def eprint(*args: object) -> None:
    print(*args, file=sys.stderr)


def is_skipped(path: Path, root: Path) -> bool:
    try:
        rel = path.resolve().relative_to(root.resolve())
    except Exception:
        return False
    return any(part in SKIP_DIRS for part in rel.parts)


def iter_files(root: Path, max_files: int = 20000) -> List[Path]:
    files: List[Path] = []
    for dirpath, dirnames, filenames in os.walk(root):
        dirnames[:] = sorted(d for d in dirnames if d not in SKIP_DIRS)
        for name in sorted(filenames):
            p = Path(dirpath) / name
            if is_skipped(p, root):
                continue
            files.append(p)
            if len(files) >= max_files:
                return files
    return files


def read_text(path: Path) -> str:
    try:
        return path.read_text(encoding="utf-8", errors="replace")
    except OSError:
        return ""


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    try:
        with path.open("rb") as f:
            for chunk in iter(lambda: f.read(1024 * 1024), b""):
                h.update(chunk)
    except OSError:
        return ""
    return h.hexdigest()


def git_head(root: Path) -> Optional[str]:
    try:
        out = subprocess.run(
            ["git", "rev-parse", "--short", "HEAD"],
            cwd=str(root),
            capture_output=True,
            text=True,
            timeout=5,
        )
        if out.returncode == 0:
            return out.stdout.strip()
    except Exception:
        pass
    return None


# ---------------------------------------------------------------------------
# Frontmatter (small, explicit subset; avoids a YAML dependency)
# ---------------------------------------------------------------------------

def parse_scalar(value: str) -> object:
    value = value.strip()
    if not value:
        return ""
    if (value.startswith('"') and value.endswith('"')) or (value.startswith("'") and value.endswith("'")):
        return value[1:-1]
    if value.startswith("[") and value.endswith("]"):
        inner = value[1:-1].strip()
        if not inner:
            return []
        return [parse_scalar(part) for part in inner.split(",")]
    low = value.lower()
    if low in ("true", "yes", "on"):
        return True
    if low in ("false", "no", "off"):
        return False
    if low in ("null", "~"):
        return None
    return value


def parse_frontmatter(text: str) -> Tuple[Dict[str, object], str]:
    lines = text.splitlines()
    if not lines or lines[0].strip() != "---":
        return {}, text
    end = None
    for i in range(1, len(lines)):
        if lines[i].strip() == "---":
            end = i
            break
    if end is None:
        return {}, text
    fm_lines = lines[1:end]
    body = "\n".join(lines[end + 1 :])

    data: Dict[str, object] = {}
    in_sdd = False
    current_list: Optional[str] = None

    for raw in fm_lines:
        if not raw.strip() or raw.lstrip().startswith("#"):
            continue
        if raw.startswith("sdd:"):
            in_sdd = True
            data["sdd"] = {}
            current_list = None
            continue
        if not in_sdd:
            continue
        if raw and not raw[0].isspace():
            break
        stripped = raw.strip()
        if stripped.startswith("- "):
            if current_list is not None:
                sdd = data["sdd"]
                if isinstance(sdd, dict):
                    sdd.setdefault(current_list, [])
                    val = sdd[current_list]
                    if isinstance(val, list):
                        val.append(parse_scalar(stripped[2:]))
            continue
        if ":" in stripped:
            key, value = stripped.split(":", 1)
            key = key.strip()
            value = value.strip()
            sdd = data["sdd"]
            if not isinstance(sdd, dict):
                continue
            if value == "":
                sdd[key] = []
                current_list = key
            else:
                sdd[key] = parse_scalar(value)
                current_list = None
    return data, body


def sdd_meta(text: str) -> Dict[str, object]:
    data, _ = parse_frontmatter(text)
    meta = data.get("sdd")
    return meta if isinstance(meta, dict) else {}


# ---------------------------------------------------------------------------
# Inventory
# ---------------------------------------------------------------------------

def detect_languages(files: Iterable[Path]) -> List[Tuple[str, int]]:
    counts: Dict[str, int] = {}
    for p in files:
        lang = LANG_BY_EXT.get(p.suffix.lower())
        if lang:
            counts[lang] = counts.get(lang, 0) + 1
    return sorted(counts.items(), key=lambda kv: (-kv[1], kv[0]))


def detect_commands(root: Path) -> Dict[str, object]:
    result: Dict[str, object] = {}
    pkg = root / "package.json"
    if pkg.exists():
        try:
            data = json.loads(read_text(pkg))
            scripts = data.get("scripts", {})
            if isinstance(scripts, dict):
                result["package_scripts"] = {str(k): str(v) for k, v in scripts.items()}
        except Exception:
            result["package_scripts_error"] = "package.json is not valid JSON"
    makefile = root / "Makefile"
    if makefile.exists():
        targets = re.findall(r"(?m)^([A-Za-z0-9_.-]+)\s*:", read_text(makefile))
        result["make_targets"] = sorted(set(targets))[:50]
    return result


def entry_candidates(root: Path) -> List[str]:
    patterns = [
        "src/main.*", "src/index.*", "src/app.*", "src/server.*",
        "main.*", "index.*", "app.*", "server.*", "manage.py",
        "cmd/*/main.go", "src/App.*", "src/main/java/**/Application.java",
    ]
    out: Set[str] = set()
    for pattern in patterns:
        for m in glob.glob(str(root / pattern), recursive=True):
            p = Path(m)
            if p.is_file() and not is_skipped(p, root):
                try:
                    out.add(p.relative_to(root).as_posix())
                except ValueError:
                    pass
    return sorted(out)[:20]


def detect_java(root: Path) -> Optional[Dict[str, object]]:
    all_files = iter_files(root, 20000)
    build_files: List[str] = [name for name in JAVA_BUILD_FILES if (root / name).is_file()]
    for path in all_files:
        if path.name in JAVA_BUILD_FILES and path.parent != root:
            try:
                rel = path.relative_to(root).as_posix()
            except ValueError:
                continue
            if rel not in build_files:
                build_files.append(rel)
    build_files = sorted(set(build_files))[:40]
    wrappers = [name for name in JAVA_WRAPPERS if (root / name).is_file()]
    if not build_files and not wrappers:
        return None
    text = "\n".join(read_text(root / name) for name in build_files)
    version = None
    for pattern in (
        r"<java\.version>\s*([^<\s]+)",
        r"<maven\.compiler\.release>\s*([^<\s]+)",
        r"<maven\.compiler\.source>\s*([^<\s]+)",
        r"<source>\s*([^<\s]+)",
        r"sourceCompatibility\s*=\s*['\"]?([^'\"\s]+)",
        r"JavaLanguageVersion\.of\(\s*(\d+)\s*\)",
        r"(?m)^\s*java\s*=\s*['\"]?(\d+)",
    ):
        match = re.search(pattern, text)
        if match:
            version = match.group(1)
            break
    modules = re.findall(r"<module>\s*([^<]+?)\s*</module>", text)
    for include_args in re.findall(r"include\s*\(([^)]*)\)", text):
        modules += re.findall(r"['\"]([^'\"]+)['\"]", include_args)
    modules += re.findall(r"(?m)^\s*include\s+['\"]([^'\"]+)['\"]", text)
    modules = sorted({item.strip() for item in modules if item.strip()})

    lower = text.lower()
    frameworks: List[str] = []
    for name, needles in {
        "Spring Boot": ["spring-boot", "spring-boot-starter", "spring.boot", "springframework.boot"],
        "Jakarta EE": ["jakartaee", "jakarta.enterprise", "jakarta.ws.rs", "payara", "glassfish"],
        "Quarkus": ["quarkus"],
        "Micronaut": ["micronaut"],
    }.items():
        if any(needle in lower for needle in needles):
            frameworks.append(name)
    runtime: List[str] = []
    for name, needles in {
        "PostgreSQL": ["postgresql"],
        "MySQL": ["mysql"],
        "H2": ["h2"],
        "Redis": ["redis"],
        "Testcontainers": ["testcontainers"],
        "Docker Compose": ["docker-compose", "docker compose"],
        "Payara/Arquillian": ["payara", "arquillian"],
    }.items():
        if any(needle in lower for needle in needles):
            runtime.append(name)

    test_command = None
    if any(item.lower().startswith("mvnw") for item in wrappers):
        test_command = "mvnw test" if "mvnw.cmd" in wrappers else "./mvnw test"
    elif any(item.lower().startswith("gradlew") for item in wrappers):
        test_command = "gradlew test" if "gradlew.bat" in wrappers else "./gradlew test"
    elif "pom.xml" in build_files:
        test_command = "mvn test"
    elif any(item.startswith("build.gradle") or item.startswith("settings.gradle") for item in build_files):
        test_command = "gradle test"

    build_command = None
    if any(item.lower().startswith("mvnw") for item in wrappers):
        build_command = "mvnw -DskipTests package" if "mvnw.cmd" in wrappers else "./mvnw -DskipTests package"
    elif any(item.lower().startswith("gradlew") for item in wrappers):
        build_command = "gradlew build -x test" if "gradlew.bat" in wrappers else "./gradlew build -x test"
    elif "pom.xml" in build_files:
        build_command = "mvn -DskipTests package"
    elif any(item.startswith("build.gradle") or item.startswith("settings.gradle") for item in build_files):
        build_command = "gradle build -x test"

    main_count = 0
    test_count = 0
    entry_points: List[str] = []
    for path in all_files:
        if path.suffix.lower() != ".java":
            continue
        try:
            rel = path.relative_to(root).as_posix()
        except ValueError:
            continue
        is_main = "/src/main/java/" in rel or rel.startswith("src/main/java/")
        is_test = "/src/test/java/" in rel or rel.startswith("src/test/java/")
        if is_main:
            main_count += 1
            if len(entry_points) < 20:
                content = read_text(path)
                if "@SpringBootApplication" in content or re.search(r"public\s+static\s+void\s+main\s*\(", content):
                    entry_points.append(rel)
        elif is_test:
            test_count += 1

    return {
        "build_files": build_files,
        "wrappers": wrappers,
        "java_version": version,
        "modules": modules,
        "frameworks": frameworks,
        "runtime": runtime,
        "build_command": build_command,
        "test_command": test_command,
        "main_java_files": main_count,
        "test_java_files": test_count,
        "entry_points": sorted(entry_points),
    }


def cmd_inventory(args: argparse.Namespace) -> int:
    root = Path(args.root).resolve()
    if not root.is_dir():
        eprint(f"Not a directory: {root}")
        return 2
    files = iter_files(root, args.max_files)
    langs = detect_languages(files)
    top: Dict[str, int] = {}
    for p in files:
        try:
            rel = p.relative_to(root)
        except ValueError:
            continue
        if len(rel.parts) > 1:
            top[rel.parts[0]] = top.get(rel.parts[0], 0) + 1
    top_items = sorted(top.items(), key=lambda kv: (-kv[1], kv[0]))[:15]
    manifests = [name for name in MANIFEST_FILES if (root / name).exists()]
    tests = [d for d in ("tests", "test", "__tests__", "spec", "e2e") if (root / d).is_dir()]
    ci = []
    for pattern in (".github/workflows/*.yml", ".github/workflows/*.yaml", ".gitlab-ci.yml", "Jenkinsfile", "azure-pipelines.yml", ".circleci/config.yml"):
        ci.extend(Path(m).relative_to(root).as_posix() for m in glob.glob(str(root / pattern)) if Path(m).is_file())
    docs = [p.relative_to(root).as_posix() for p in files if p.suffix.lower() == ".md" and "docs" in p.relative_to(root).parts]
    docs = sorted(docs)[:40]
    openspec = None
    if (root / "openspec" / "config.yaml").exists():
        openspec = "openspec/config.yaml (2.x)"
    elif (root / "openspec" / "project.md").exists():
        openspec = "openspec/project.md (1.x)"
    java = detect_java(root)

    result = {
        "root": str(root),
        "files_scanned": len(files),
        "languages": langs,
        "manifests": manifests,
        "commands": detect_commands(root),
        "java": java,
        "test_dirs": tests,
        "ci": sorted(set(ci)),
        "top_level_dirs": top_items,
        "entry_candidates": entry_candidates(root),
        "docs": docs,
        "openspec": openspec,
        "git_head": git_head(root),
    }
    if args.json:
        print(json.dumps(result, ensure_ascii=False, indent=2))
        return 0

    print("# Inventory")
    print(f"\n- Root: `{root}`")
    print(f"- Files scanned: {len(files)} (limit {args.max_files})")
    if result["git_head"]:
        print(f"- Git HEAD: `{result['git_head']}`")
    if langs:
        print("- Languages: " + ", ".join(f"{name} ({count})" for name, count in langs[:12]))
    if manifests:
        print("- Manifests: " + ", ".join(manifests))
    if isinstance(java, dict):
        print("\n## Java\n")
        print(f"- Build files: {', '.join(f'`{x}`' for x in java['build_files']) or 'none'}")
        print(f"- Wrappers: {', '.join(f'`{x}`' for x in java['wrappers']) or 'none'}")
        print(f"- Java version: {java['java_version'] or 'unknown'}")
        print(f"- Modules: {', '.join(java['modules']) or 'none'}")
        print(f"- Frameworks: {', '.join(java['frameworks']) or 'none'}")
        print(f"- Runtime hints: {', '.join(java['runtime']) or 'none'}")
        print(f"- Build command: `{java['build_command']}`" if java["build_command"] else "- Build command: none")
        print(f"- Test command: `{java['test_command']}`" if java["test_command"] else "- Test command: none")
        print(f"- Java files: main={java['main_java_files']}, test={java['test_java_files']}")
        if java["entry_points"]:
            print("- Entry points: " + ", ".join(f"`{x}`" for x in java["entry_points"][:10]))
    commands = result["commands"]
    if isinstance(commands, dict) and commands.get("package_scripts"):
        print("\n## Package scripts\n")
        for name, command in commands["package_scripts"].items():  # type: ignore[union-attr]
            print(f"- `{name}`: `{command}`")
    if isinstance(commands, dict) and commands.get("make_targets"):
        print("\n## Make targets\n")
        print(", ".join(f"`{t}`" for t in commands["make_targets"]))  # type: ignore[arg-type]
    if tests:
        print("\n## Test directories\n")
        print(", ".join(f"`{d}`" for d in tests))
    if ci:
        print("\n## CI\n")
        for item in ci:
            print(f"- `{item}`")
    if top_items:
        print("\n## Top-level dirs\n")
        for name, count in top_items:
            print(f"- `{name}/`: {count} files")
    if result["entry_candidates"]:
        print("\n## Entry candidates\n")
        for item in result["entry_candidates"]:  # type: ignore[union-attr]
            print(f"- `{item}`")
    if docs:
        print("\n## Existing docs\n")
        for item in docs:
            print(f"- `{item}`")
    if openspec:
        print(f"\n## OpenSpec\n\n- {openspec}")
    return 0


# ---------------------------------------------------------------------------
# Manifest
# ---------------------------------------------------------------------------

def expand_sources(root: Path, patterns: Sequence[str]) -> Dict[str, List[str]]:
    """Return pattern -> sorted relative file list. Supports leading ! exclusions."""
    include: Set[str] = set()
    exclude: Set[str] = set()
    for raw in patterns:
        pattern = str(raw).strip().replace("\\", "/")
        if not pattern:
            continue
        neg = pattern.startswith("!")
        if neg:
            pattern = pattern[1:].strip()
        matched: Set[str] = set()
        for m in glob.glob(str(root / pattern), recursive=True):
            p = Path(m)
            if p.is_file() and not is_skipped(p, root):
                try:
                    rel = p.relative_to(root).as_posix()
                except ValueError:
                    continue
                if rel in EVIDENCE_EXCLUDE or rel.startswith("docs/sdd/features/"):
                    continue
                matched.add(rel)
        if neg:
            exclude.update(matched)
        else:
            include.update(matched)
    files = sorted(include - exclude)
    return {"files": files}


def build_manifest(root: Path) -> Dict[str, object]:
    docs: Dict[str, object] = {}
    candidates: List[Path] = []
    agents = root / "AGENTS.md"
    if agents.is_file():
        candidates.append(agents)
    docs_dir = root / "docs"
    if docs_dir.is_dir():
        candidates.extend(sorted(docs_dir.rglob("*.md")))
    for path in candidates:
        if not path.is_file():
            continue
        rel = path.relative_to(root).as_posix()
        if rel.startswith("docs/sdd/features/"):
            continue
        text = read_text(path)
        meta = sdd_meta(text)
        sources = meta.get("sources")
        if not isinstance(sources, list):
            continue
        source_patterns = [str(item) for item in sources]
        files = expand_sources(root, source_patterns)["files"]
        hashes = {}
        for file_rel in files:
            digest = sha256_file(root / file_rel)
            if digest:
                hashes[file_rel] = digest
        docs[rel] = {
            "kind": meta.get("kind"),
            "scope": meta.get("scope"),
            "verified": meta.get("verified"),
            "sources": source_patterns,
            "files": files,
            "hashes": hashes,
        }
    return {
        "version": 1,
        "root": ".",
        "generated_at": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "git_head": git_head(root),
        "docs": docs,
    }


def manifest_files(entry: object) -> Set[str]:
    if not isinstance(entry, dict):
        return set()
    files = entry.get("files")
    if isinstance(files, list):
        return {str(item) for item in files}
    # Legacy shape: sources -> {pattern: {files: [...]}}
    sources = entry.get("sources")
    if isinstance(sources, dict):
        out: Set[str] = set()
        for info in sources.values():
            if isinstance(info, dict) and isinstance(info.get("files"), list):
                out.update(str(item) for item in info["files"])
        return out
    return set()


def compare_manifest(root: Path, current: Dict[str, object]) -> Dict[str, object]:
    manifest_path = root / "docs" / "sdd" / "manifest.json"
    if not manifest_path.is_file():
        return {"status": "missing", "path": manifest_path.as_posix(), "docs": {}}
    try:
        old = json.loads(read_text(manifest_path))
    except Exception:
        return {"status": "invalid", "path": manifest_path.as_posix(), "docs": {}}
    old_docs = old.get("docs", {}) if isinstance(old, dict) else {}
    new_docs = current.get("docs", {}) if isinstance(current, dict) else {}
    if not isinstance(old_docs, dict) or not isinstance(new_docs, dict):
        return {"status": "invalid", "path": manifest_path.as_posix(), "docs": {}}
    report: Dict[str, object] = {}
    for doc, entry in new_docs.items():
        old_entry = old_docs.get(doc)
        if old_entry is None:
            report[doc] = {"status": "new"}
            continue
        old_files = manifest_files(old_entry)
        new_files = manifest_files(entry)
        changed = sorted(old_files ^ new_files)
        old_hashes = old_entry.get("hashes", {}) if isinstance(old_entry, dict) else {}
        new_hashes = entry.get("hashes", {}) if isinstance(entry, dict) else {}
        if isinstance(old_hashes, dict) and isinstance(new_hashes, dict):
            for rel, digest in new_hashes.items():
                if rel in old_hashes and old_hashes[rel] != digest:
                    changed.append(str(rel))
        if changed:
            report[doc] = {"status": "stale", "changed": sorted(set(changed))[:50]}
        else:
            report[doc] = {"status": "fresh"}
    for doc in old_docs:
        if doc not in new_docs:
            report[str(doc)] = {"status": "removed"}
    return {"status": "ok", "path": manifest_path.as_posix(), "docs": report}


def cmd_manifest(args: argparse.Namespace) -> int:
    root = Path(args.root).resolve()
    if not root.is_dir():
        eprint(f"Not a directory: {root}")
        return 2
    manifest = build_manifest(root)
    comparison = compare_manifest(root, manifest)
    manifest_path = root / "docs" / "sdd" / "manifest.json"
    if args.write:
        manifest_path.parent.mkdir(parents=True, exist_ok=True)
        manifest_path.write_text(json.dumps(manifest, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        # The pre-write comparison is useful for refresh, but after --write the
        # manifest is intentionally reset. Report against the new manifest so the
        # output does not claim the docs are stale immediately after writing.
        comparison = compare_manifest(root, build_manifest(root))

    if args.json:
        print(json.dumps({"manifest": manifest, "comparison": comparison, "written": bool(args.write)}, ensure_ascii=False, indent=2))
        return 0

    docs = manifest.get("docs", {})
    count = len(docs) if isinstance(docs, dict) else 0
    print("# Manifest")
    print(f"\n- Docs with `sdd.sources`: {count}")
    print(f"- Written: `{manifest_path.as_posix()}`" if args.write else "- Dry run (use `--write` to save)")
    if comparison.get("status") == "ok":
        entries = comparison.get("docs", {})
        if isinstance(entries, dict):
            stale = [d for d, info in entries.items() if isinstance(info, dict) and info.get("status") == "stale"]
            new = [d for d, info in entries.items() if isinstance(info, dict) and info.get("status") == "new"]
            fresh = [d for d, info in entries.items() if isinstance(info, dict) and info.get("status") == "fresh"]
            removed = [d for d, info in entries.items() if isinstance(info, dict) and info.get("status") == "removed"]
            print(f"- Fresh: {len(fresh)}  Stale: {len(stale)}  New: {len(new)}  Removed: {len(removed)}")
            for doc in stale:
                changed = entries[doc].get("changed", []) if isinstance(entries[doc], dict) else []
                print(f"  - stale: `{doc}`" + (f" ({', '.join(changed[:5])})" if changed else ""))
            for doc in new:
                print(f"  - new: `{doc}`")
            for doc in removed:
                print(f"  - removed: `{doc}`")
    else:
        print(f"- Comparison: {comparison.get('status')} ({comparison.get('path')})")
    if args.write:
        print("\nManifest written (freshness reset). Next: preserve human decisions and answers; run `check`.")
    else:
        print("\nNext: refresh only stale docs; preserve human decisions and answers.")
    return 0


# ---------------------------------------------------------------------------
# Check
# ---------------------------------------------------------------------------

def slugify_heading(text: str) -> str:
    text = text.strip().lower()
    text = re.sub(r"[^\w\s-]", "", text, flags=re.UNICODE)
    text = re.sub(r"\s+", "-", text)
    return text.strip("-")


def heading_slugs(text: str) -> Set[str]:
    return {slugify_heading(m.group(2)) for m in HEADING_RE.finditer(text)}


def strip_code(text: str) -> str:
    text = re.sub(r"```.*?```", "", text, flags=re.S)
    text = re.sub(r"`[^`]*`", "", text)
    return text


def check_links(root: Path, doc: Path, text: str) -> List[str]:
    errors: List[str] = []
    slugs: Optional[Set[str]] = None
    text = strip_code(text)
    for match in LINK_RE.finditer(text):
        raw = match.group(1).strip()
        if not raw or raw.startswith(("<", "#")):
            continue
        if re.match(r"^(https?|mailto|tel|data):", raw, re.IGNORECASE):
            continue
        target = raw.split("?", 1)[0]
        path_part, _, anchor = target.partition("#")
        if not path_part:
            if slugs is None:
                slugs = heading_slugs(text)
            if anchor and anchor not in slugs:
                errors.append(f"{doc}: broken local anchor #{anchor}")
            continue
        path_part = path_part.strip("<>")
        resolved = (doc.parent / path_part).resolve()
        try:
            resolved.relative_to(root.resolve())
        except ValueError:
            errors.append(f"{doc}: link escapes repo: {raw}")
            continue
        if not resolved.exists():
            errors.append(f"{doc}: broken link: {raw}")
            continue
        if anchor and resolved.suffix.lower() == ".md":
            target_slugs = heading_slugs(read_text(resolved))
            if anchor not in target_slugs:
                errors.append(f"{doc}: broken anchor: {raw}")
    return errors


ANCHOR_RE = re.compile(
    r"`([^`\s]+?\.(?:java|kt|xml|yml|yaml|properties|xhtml|js|ts|tsx|sql|gradle|kts|toml|json))"
    r"(?:#([A-Za-z0-9_.$]+))?`"
)


def resolve_anchor_path(root: Path, raw: str) -> Optional[Path]:
    raw = raw.strip().rstrip("#")
    if raw.startswith("./"):
        raw = raw[2:]
    if not raw or any(ch in raw for ch in "*?{}<>[]|"):
        return None
    direct = root / raw
    if direct.is_file():
        return direct
    # Allow package-relative anchors such as domain/model/cargo/Cargo.java.
    for base in (
        "src/main/java", "src/test/java", "src/main/resources", "src/main/webapp",
        "src/test/resources", ".github/workflows", "src/main/liberty/config", "src/main",
    ):
        matches = list((root / base).glob(f"**/{raw}"))
        if len(matches) == 1 and matches[0].is_file():
            return matches[0]
    return None


def check_code_anchors(root: Path, doc: Path, text: str) -> List[str]:
    warnings: List[str] = []
    seen: Set[str] = set()
    for match in ANCHOR_RE.finditer(text):
        raw, symbol = match.group(1).strip("`").rstrip("#"), match.group(2)
        if raw.startswith(("http://", "https://", "/")):
            continue
        if not raw or any(ch in raw for ch in "*?{}<>[]|、，；。：\"'"):
            continue
        key = raw + (f"#{symbol}" if symbol else "")
        if key in seen:
            continue
        seen.add(key)
        resolved = resolve_anchor_path(root, raw)
        if resolved is None:
            # Short filenames are often ambiguous (main vs DTO); only warn for path-like anchors.
            if "/" in raw:
                warnings.append(f"{doc}: missing code anchor `{key}`")
            continue
        if symbol:
            content = read_text(resolved)
            parts = [part for part in re.split(r"[.#]", symbol) if part]
            if parts and not all(part in content for part in parts):
                warnings.append(f"{doc}: anchor symbol not found `{key}`")
    return warnings


def check_secrets(doc: Path, text: str) -> Tuple[List[str], List[str]]:
    errors: List[str] = []
    warnings: List[str] = []
    for name, pattern in HARD_SECRETS:
        for m in pattern.finditer(text):
            line = text.count("\n", 0, m.start()) + 1
            errors.append(f"{doc}:{line}: possible {name}")
    for name, pattern in SOFT_SECRETS:
        for m in pattern.finditer(text):
            line = text.count("\n", 0, m.start()) + 1
            warnings.append(f"{doc}:{line}: {name} (verify it is not a real secret)")
    return errors, warnings


def check_unknowns(doc: Path, text: str) -> Tuple[int, int, List[str]]:
    blocks = re.split(r"(?m)^###\s+", text)
    open_count = 0
    blocking: List[str] = []
    for block in blocks[1:]:
        qid_match = re.match(r"(Q-\d+)", block)
        qid = qid_match.group(1) if qid_match else "Q-?"
        status_match = re.search(r"(?im)\bStatus:\s*(\w+)", block)
        blocking_match = re.search(r"(?im)\bBlocking:\s*(\w+)", block)
        status = status_match.group(1).lower() if status_match else "open"
        is_blocking = blocking_match.group(1).lower() in ("yes", "true", "1") if blocking_match else False
        if status == "open":
            open_count += 1
            if is_blocking:
                blocking.append(qid)
    warnings = [f"{doc}: blocking unknown {qid} is still open" for qid in blocking]
    return open_count, len(blocking), warnings


def check_feature_reports(root: Path) -> Tuple[List[str], List[str]]:
    errors: List[str] = []
    warnings: List[str] = []
    features_dir = root / "docs" / "sdd" / "features"
    if not features_dir.is_dir():
        return errors, warnings
    for path in sorted(features_dir.glob("*/READINESS.md")):
        rel = path.relative_to(root).as_posix()
        text = read_text(path)
        if not text.strip():
            errors.append(f"{rel}: empty feature readiness report")
            continue
        verdict_match = re.search(r"(?im)^\s*-\s*Verdict:\s*(.+)$", text)
        verdict_value = verdict_match.group(1).strip() if verdict_match else ""
        verdict_value = re.sub(r"^[*_`\s]+|[*_`\s]+$", "", verdict_value)
        if (
            not verdict_match
            or not re.match(r"(READY_WITH_ASSUMPTIONS|NOT_READY|READY)\b", verdict_value)
            or any(ch in verdict_value for ch in "/<|")
        ):
            warnings.append(
                f"{rel}: missing/invalid `- Verdict: <READY|READY_WITH_ASSUMPTIONS|NOT_READY>` (unfilled menus are invalid)"
            )
        if "## Gaps" not in text and "## 缺失" not in text:
            warnings.append(f"{rel}: missing `## Gaps` section")
        if "## Scores" not in text and "## 评分" not in text:
            warnings.append(f"{rel}: missing `## Scores` section")
        if "## Security-change gate" in text:
            normalized_text = re.sub(r"[^a-z0-9]", "", text.lower())
            required_rows = (
                "Activation/wiring",
                "Default state",
                "Role model",
                "Identity store",
                "Authority contract",
                "401 vs 403",
                "Client/test",
                "Credential storage",
            )
            missing_rows = [
                row
                for row in required_rows
                if re.sub(r"[^a-z0-9]", "", row.lower()) not in normalized_text
            ]
            if missing_rows:
                warnings.append(
                    f"{rel}: security gate is missing rows: {', '.join(missing_rows)}"
                )
            if "Scope/non-goal check" not in text:
                warnings.append(f"{rel}: security feature report is missing `Scope/non-goal check`")
    return errors, warnings


def cmd_check(args: argparse.Namespace) -> int:
    root = Path(args.root).resolve()
    if not root.is_dir():
        eprint(f"Not a directory: {root}")
        return 2
    errors: List[str] = []
    warnings: List[str] = []
    docs: List[str] = []

    for rel in REQUIRED_DOCS:
        path = root / rel
        if not path.is_file():
            if args.allow_missing:
                warnings.append(f"{rel}: missing (allowed by --allow-missing)")
            else:
                errors.append(f"{rel}: missing required doc")
        else:
            docs.append(rel)

    domain_docs: List[Path] = []
    single_domain = root / "docs" / "DOMAIN.md"
    if single_domain.is_file():
        domain_docs.append(single_domain)
    domain_dir = root / "docs" / "domain"
    if domain_dir.is_dir():
        domain_docs.extend(sorted(domain_dir.glob("*.md")))
    if not domain_docs:
        if args.allow_missing:
            warnings.append("docs/DOMAIN.md or docs/domain/*.md: missing (allowed by --allow-missing)")
        else:
            errors.append("docs/DOMAIN.md or docs/domain/*.md: missing required domain doc")
    else:
        docs.extend(path.relative_to(root).as_posix() for path in domain_docs)

    for rel in OPTIONAL_DOCS:
        path = root / rel
        if not path.is_file():
            warnings.append(f"{rel}: optional doc missing")
        else:
            docs.append(rel)

    for rel in docs:
        path = root / rel
        text = read_text(path)
        if not text.strip():
            errors.append(f"{rel}: empty doc")
            continue
        line_count = len(text.splitlines())
        budget = BUDGETS.get(rel)
        if budget is None and rel.startswith("docs/domain/"):
            budget = 300
        if budget is not None and line_count > budget:
            warnings.append(f"{rel}: {line_count} lines (budget {budget})")
        if PLACEHOLDER_RE.search(text):
            warnings.append(f"{rel}: contains TODO/TBD/待补充/待确认 placeholder")
        if rel == "docs/sdd/READINESS.md":
            if not re.search(r"(?im)^\s*(?:#+\s*)?[*_`]*\s*Level:\s*[*_`]*\s*L[0-4]\b", text):
                warnings.append(f"{rel}: missing/invalid `Level: L0..L4`")
            if re.search(r"(?im)^\s*(?:#+\s*)?[*_`]*\s*Level:\s*[*_`]*\s*L3\b", text) and "false READY" not in text:
                warnings.append(f"{rel}: L3 requires an explicit zero-false-READY calibration gate")
        if rel != "AGENTS.md":
            meta = sdd_meta(text)
            if not meta:
                warnings.append(f"{rel}: missing sdd frontmatter")
            else:
                sources = meta.get("sources")
                if not sources:
                    warnings.append(f"{rel}: missing sdd.sources")
                elif isinstance(sources, list):
                    for source in sources:
                        pattern = str(source).strip()
                        if not pattern:
                            continue
                        if "<" in pattern or ">" in pattern:
                            warnings.append(f"{rel}: unresolved placeholder in sdd.sources: `{pattern}`")
                            continue
                        if not expand_sources(root, [pattern])["files"]:
                            warnings.append(f"{rel}: sdd.sources pattern matches no files: `{pattern}`")
                if not meta.get("verified"):
                    warnings.append(f"{rel}: missing sdd.verified")
                elif "<" in str(meta.get("verified")) or ">" in str(meta.get("verified")):
                    warnings.append(f"{rel}: unresolved sdd.verified placeholder")
                if "<" in str(meta.get("scope", "")) or ">" in str(meta.get("scope", "")):
                    warnings.append(f"{rel}: unresolved sdd.scope placeholder")
        errors.extend(check_links(root, path, text))
        warnings.extend(check_code_anchors(root, path, text))
        secret_errors, secret_warnings = check_secrets(path, text)
        errors.extend(secret_errors)
        warnings.extend(secret_warnings)
        if rel.endswith("UNKNOWNS.md"):
            open_count, blocking_count, unknown_warnings = check_unknowns(path, text)
            if blocking_count and args.strict:
                errors.extend(unknown_warnings)
            else:
                warnings.extend(unknown_warnings)
            if open_count > 30:
                warnings.append(f"{rel}: {open_count} open questions (budget 30; archive resolved entries)")

    feature_errors, feature_warnings = check_feature_reports(root)
    errors.extend(feature_errors)
    warnings.extend(feature_warnings)

    comparison = compare_manifest(root, build_manifest(root))
    if comparison.get("status") == "ok":
        entries = comparison.get("docs", {})
        if isinstance(entries, dict):
            for doc, info in entries.items():
                if isinstance(info, dict) and info.get("status") == "stale":
                    warnings.append(f"{doc}: evidence changed since last manifest; refresh needed")
                if isinstance(info, dict) and info.get("status") == "new":
                    warnings.append(f"{doc}: not in manifest; run `manifest --write`")

    if args.json:
        print(json.dumps({"root": str(root), "errors": errors, "warnings": warnings}, ensure_ascii=False, indent=2))
    else:
        print("# SDD-Ready Check")
        print(f"\n- Root: `{root}`")
        print(f"- Errors: {len(errors)}  Warnings: {len(warnings)}")
        if errors:
            print("\n## Errors\n")
            for item in errors:
                print(f"- [ERROR] {item}")
        if warnings:
            print("\n## Warnings\n")
            for item in warnings:
                print(f"- [WARN] {item}")
        if not errors and not warnings:
            print("\nAll checks passed.")
    if errors:
        return 1
    if args.strict and warnings:
        return 1
    return 0


# ---------------------------------------------------------------------------
# CLI
# ---------------------------------------------------------------------------

def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="sdd-ready helper (stdlib only)")
    parser.add_argument("--version", action="version", version="0.3.0")
    sub = parser.add_subparsers(dest="command", required=True)

    inv = sub.add_parser("inventory", help="detect languages, manifests, commands, entry points")
    inv.add_argument("--root", default=".")
    inv.add_argument("--max-files", type=int, default=20000)
    inv.add_argument("--json", action="store_true")
    inv.set_defaults(func=cmd_inventory)

    chk = sub.add_parser("check", help="check docs, links, budgets, secrets, unknowns")
    chk.add_argument("--root", default=".")
    chk.add_argument("--json", action="store_true")
    chk.add_argument("--strict", action="store_true", help="treat warnings as failures")
    chk.add_argument("--allow-missing", action="store_true", help="warn instead of fail on missing docs")
    chk.set_defaults(func=cmd_check)

    man = sub.add_parser("manifest", help="hash doc evidence sources and report stale docs")
    man.add_argument("--root", default=".")
    man.add_argument("--write", action="store_true")
    man.add_argument("--json", action="store_true")
    man.set_defaults(func=cmd_manifest)

    return parser


def main(argv: Optional[Sequence[str]] = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    return int(args.func(args))


if __name__ == "__main__":
    raise SystemExit(main())
