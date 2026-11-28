"""Repository inventory: languages, manifests, commands, entry points, docs."""
from __future__ import annotations

import argparse
import glob
import json
import re
from pathlib import Path
from typing import Dict, Iterable, List, Set, Tuple

from sdd_ready_lib.constants import LANG_BY_EXT, MANIFEST_FILES
from sdd_ready_lib.fsutil import git_head, is_skipped, iter_files, read_text
from sdd_ready_lib.java_inventory import detect_java
from sdd_ready_lib.output import EXIT_OK, EXIT_USAGE, eprint, print_json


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


def cmd_inventory(args: argparse.Namespace) -> int:
    root = Path(args.root).resolve()
    if not root.is_dir():
        eprint(f"Not a directory: {root}")
        return EXIT_USAGE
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
        print_json(result)
        return EXIT_OK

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
    return EXIT_OK
