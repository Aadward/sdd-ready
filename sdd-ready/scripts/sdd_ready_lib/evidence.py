"""Evidence manifests: expand sdd.sources, hash files, compare freshness."""
from __future__ import annotations

import argparse
import glob
import json
from datetime import datetime, timezone
from pathlib import Path
from typing import Dict, List, Optional, Sequence, Set

from sdd_ready_lib.constants import (
    DOMAIN_DIR,
    DOMAIN_DOC,
    EVIDENCE_EXCLUDE,
    FEATURES_DIR,
    MANIFEST_REL,
    OPTIONAL_DOCS,
)
from sdd_ready_lib.fsutil import git_head, is_skipped, read_text, sha256_file
from sdd_ready_lib.frontmatter import sdd_meta
from sdd_ready_lib.output import EXIT_OK, EXIT_USAGE, print_json, resolve_cli_root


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
                if rel in EVIDENCE_EXCLUDE or rel.startswith(FEATURES_DIR + "/"):
                    continue
                matched.add(rel)
        if neg:
            exclude.update(matched)
        else:
            include.update(matched)
    files = sorted(include - exclude)
    return {"files": files}


def expand_source_files(root: Path, patterns: Sequence[str]) -> List[str]:
    """Return the sorted relative files matched by *patterns*."""
    return expand_sources(root, patterns)["files"]


def source_pattern_issue(pattern: str) -> Optional[str]:
    """Return a diagnostic for an empty or unresolved source pattern."""
    if not pattern:
        return "empty sdd.sources pattern"
    if "<" in pattern or ">" in pattern:
        return f"unresolved placeholder in sdd.sources: `{pattern}`"
    return None


def optional_source_pattern(pattern: str) -> bool:
    """Return true when *pattern* names a documented optional/mergeable doc."""
    normalized = pattern.strip().replace("\\", "/")
    if normalized.startswith("./"):
        normalized = normalized[2:]
    return normalized in OPTIONAL_DOCS


def resolve_source_pattern(
    root: Path, pattern: str, *, allow_optional: bool = False
) -> Optional[List[str]]:
    """Resolve one source pattern.

    Returns the matched files, ``[]`` when an alternative layout or an optional
    document explains the zero match, and ``None`` when the source is missing.
    """
    files = expand_source_files(root, [pattern])
    if files:
        return files
    if domain_layout_alternative(root, pattern):
        return []
    if allow_optional and optional_source_pattern(pattern):
        return []
    return None


def domain_layout_alternative(root: Path, pattern: str) -> bool:
    """Return true when *pattern* cites the other supported domain-doc layout."""
    normalized = pattern.strip().replace("\\", "/")
    if normalized.startswith("./"):
        normalized = normalized[2:]
    if normalized == DOMAIN_DOC:
        domain_dir = root / DOMAIN_DIR
        return domain_dir.is_dir() and any(domain_dir.glob("*.md"))
    if normalized == DOMAIN_DIR or normalized.startswith(DOMAIN_DIR + "/"):
        if not (root / DOMAIN_DOC).is_file():
            return False
        # A concrete missing file under an active split layout is a real gap.
        domain_dir = root / DOMAIN_DIR
        return not (domain_dir.is_dir() and any(domain_dir.glob("*.md")))
    return False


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
        if rel.startswith(FEATURES_DIR + "/"):
            continue
        text = read_text(path)
        meta = sdd_meta(text)
        sources = meta.get("sources")
        if not isinstance(sources, list):
            continue
        source_patterns = [str(item) for item in sources]
        files = expand_source_files(root, source_patterns)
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
    manifest_path = root / MANIFEST_REL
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
    root = resolve_cli_root(args.root)
    if root is None:
        return EXIT_USAGE
    manifest = build_manifest(root)
    comparison = compare_manifest(root, manifest)
    manifest_path = root / MANIFEST_REL
    if args.write:
        manifest_path.parent.mkdir(parents=True, exist_ok=True)
        manifest_path.write_text(json.dumps(manifest, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        # The pre-write comparison is useful for refresh, but after --write the
        # manifest is intentionally reset. Report against the new manifest so the
        # output does not claim the docs are stale immediately after writing.
        comparison = compare_manifest(root, build_manifest(root))

    if args.json:
        print_json({"manifest": manifest, "comparison": comparison, "written": bool(args.write)})
        return EXIT_OK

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
    return EXIT_OK
