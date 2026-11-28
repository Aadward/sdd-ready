"""Feature-report provenance: source resolution, code/test citations."""
from __future__ import annotations

import re
from pathlib import Path
from typing import List, Optional, Set

from sdd_ready_lib.constants import LANG_BY_EXT
from sdd_ready_lib.evidence import resolve_source_pattern, source_pattern_issue
from sdd_ready_lib.frontmatter import sdd_meta

TEST_DIRS = {"test", "tests", "spec", "specs", "__tests__"}


def is_code_source(rel: str) -> bool:
    language = LANG_BY_EXT.get(Path(rel).suffix.lower())
    return language is not None and language != "Markdown"


def is_test_source(rel: str) -> bool:
    raw_parts = rel.split("/")
    lowered = [part.lower() for part in raw_parts]
    if any(part in TEST_DIRS for part in lowered[:-1]):
        return True
    name = raw_parts[-1]
    lowered_name = name.lower()
    if (
        lowered_name.startswith("test_")
        or "_test." in lowered_name
        or ".test." in lowered_name
        or ".spec." in lowered_name
        or lowered_name.endswith("_spec.rb")
    ):
        return True
    return re.search(r"(?:Test|IT)\.\w+$", name) is not None


def validate_provenance(
    root: Path,
    rel: str,
    text: str,
    verification: Optional[str],
    errors: List[str],
) -> None:
    meta = sdd_meta(text)
    sources = meta.get("sources")
    if not isinstance(sources, list) or not any(str(item).strip() for item in sources):
        errors.append(f"{rel}: missing sdd.sources")
        return

    matched_files: Set[str] = set()
    for raw in sources:
        pattern = str(raw).strip()
        issue = source_pattern_issue(pattern)
        if issue:
            errors.append(f"{rel}: {issue}")
            continue
        files = resolve_source_pattern(root, pattern, allow_optional=True)
        if files is None:
            errors.append(
                f"{rel}: missing source: sdd.sources pattern matches no files: `{pattern}`"
            )
            continue
        matched_files.update(files)

    if not any(is_code_source(item) for item in matched_files):
        errors.append(f"{rel}: sdd.sources has no code source")
    if (
        verification == "2"
        and matched_files
        and not any(is_test_source(item) for item in matched_files)
    ):
        errors.append(
            f"{rel}: Verification context is 2 but sdd.sources cites no test source"
        )
