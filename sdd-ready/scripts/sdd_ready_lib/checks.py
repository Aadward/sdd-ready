"""The ``check`` command and its document-level validators."""
from __future__ import annotations

import argparse
import re
from pathlib import Path
from typing import List, Tuple

from sdd_ready_lib.constants import (
    BUDGETS,
    DOMAIN_DIR,
    DOMAIN_DOC,
    HARD_SECRETS,
    OPTIONAL_DOCS,
    PLACEHOLDER_RE,
    REQUIRED_DOCS,
    SOFT_SECRETS,
    UNKNOWNS_OPEN_BUDGET,
)
from sdd_ready_lib.evidence import (
    build_manifest,
    compare_manifest,
    domain_layout_alternative,
    expand_sources,
)
from sdd_ready_lib.feature_reports import check_feature_reports
from sdd_ready_lib.fsutil import read_text
from sdd_ready_lib.frontmatter import sdd_meta
from sdd_ready_lib.markdown import check_code_anchors, check_links
from sdd_ready_lib.output import EXIT_FAIL, EXIT_OK, EXIT_USAGE, eprint, print_json
from sdd_ready_lib.readiness import (
    READINESS_CONTEXT_BUDGET,
    READINESS_DIR,
    detect_readiness_layout,
    validate_readiness,
)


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


def cmd_check(args: argparse.Namespace) -> int:
    root = Path(args.root).resolve()
    if not root.is_dir():
        eprint(f"Not a directory: {root}")
        return EXIT_USAGE
    errors: List[str] = []
    warnings: List[str] = []
    docs: List[str] = []
    readiness_layout = detect_readiness_layout(root)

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
    single_domain = root / DOMAIN_DOC
    if single_domain.is_file():
        domain_docs.append(single_domain)
    domain_dir = root / DOMAIN_DIR
    if domain_dir.is_dir():
        domain_docs.extend(sorted(domain_dir.glob("*.md")))
    if not domain_docs:
        if args.allow_missing:
            warnings.append(f"{DOMAIN_DOC} or {DOMAIN_DIR}/*.md: missing (allowed by --allow-missing)")
        else:
            errors.append(f"{DOMAIN_DOC} or {DOMAIN_DIR}/*.md: missing required domain doc")
    else:
        docs.extend(path.relative_to(root).as_posix() for path in domain_docs)

    for rel in OPTIONAL_DOCS:
        path = root / rel
        if not path.is_file():
            warnings.append(f"{rel}: optional doc missing")
        else:
            docs.append(rel)

    for _context, rel in readiness_layout.context_files:
        if rel not in docs:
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
        if rel == "docs/sdd/READINESS.md" and readiness_layout.layout == "index":
            # Budget is enforced per H2 context section in validate_readiness.
            budget = None
        if rel.startswith(READINESS_DIR + "/"):
            budget = READINESS_CONTEXT_BUDGET
        if budget is not None and line_count > budget:
            warnings.append(f"{rel}: {line_count} lines (budget {budget})")
        if PLACEHOLDER_RE.search(text):
            warnings.append(f"{rel}: contains TODO/TBD/待补充/待确认 placeholder")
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
                            if domain_layout_alternative(root, pattern):
                                continue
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
            if open_count > UNKNOWNS_OPEN_BUDGET:
                warnings.append(
                    f"{rel}: {open_count} open questions "
                    f"(budget {UNKNOWNS_OPEN_BUDGET}; archive resolved entries)"
                )

    readiness_errors, readiness_warnings = validate_readiness(root)
    errors.extend(readiness_errors)
    warnings.extend(readiness_warnings)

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
        print_json({"root": str(root), "errors": errors, "warnings": warnings})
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
        return EXIT_FAIL
    if args.strict and warnings:
        return EXIT_FAIL
    return EXIT_OK
