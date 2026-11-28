"""Project readiness layout discovery and index/split validation.

A repository can publish readiness in three shapes:

* ``single``   - one legacy report with one global ``Level:`` line.
* ``index``    - one ``docs/sdd/READINESS.md`` with one H2 section per context.
* ``split``    - one index plus ``docs/sdd/readiness/<context>.md`` files.

Detection is explicit and ordered. Split files win over everything else; an
index with a non-empty ``sdd.contexts`` list is next; anything else remains a
single-context report for backward compatibility.

Per-context section rules (levels, score tables, calibration, blocking gaps)
live in :mod:`sdd_ready_lib.readiness_report`.
"""
from __future__ import annotations

from pathlib import Path
from typing import Dict, List, NamedTuple, Sequence, Tuple

from sdd_ready_lib.frontmatter import sdd_meta
from sdd_ready_lib.fsutil import read_text
from sdd_ready_lib.markdown import split_blocks, strip_emphasis
from sdd_ready_lib.readiness_report import (
    CONTEXT_ID_RE,
    READINESS_CONTEXT_BUDGET,
    READINESS_DOC,
    has_scores_table,
    level_values,
    single_warnings,
    validate_context_ids,
    validate_context_report,
)

READINESS_DIR = "docs/sdd/readiness"


class ReadinessLayout(NamedTuple):
    layout: str
    contexts: Tuple[str, ...]
    context_files: Tuple[Tuple[str, str], ...]


def _contexts_from_meta(meta: object) -> Tuple[str, ...]:
    if not isinstance(meta, dict):
        return ()
    value = meta.get("contexts")
    if isinstance(value, list):
        return tuple(str(item).strip() for item in value)
    if isinstance(value, str) and value.strip():
        return (value.strip(),)
    return ()


def detect_readiness_layout(root: Path) -> ReadinessLayout:
    """Return the declared readiness layout for *root* without guessing."""
    index_path = root / READINESS_DOC
    meta = sdd_meta(read_text(index_path)) if index_path.is_file() else {}
    contexts = _contexts_from_meta(meta)

    readiness_dir = root / READINESS_DIR
    split_paths = sorted(readiness_dir.glob("*.md")) if readiness_dir.is_dir() else []
    context_files = tuple(
        (path.stem, path.relative_to(root).as_posix())
        for path in split_paths
        if path.is_file()
    )

    if context_files:
        layout = "split"
    elif any(contexts):
        layout = "index"
    else:
        layout = "single"
    return ReadinessLayout(layout=layout, contexts=contexts, context_files=context_files)


def _validate_index(text: str, contexts: Sequence[str]) -> Tuple[List[str], List[str]]:
    errors: List[str] = []
    warnings: List[str] = []
    rel = READINESS_DOC

    meta = sdd_meta(text)
    kind = str(meta.get("kind", "")).strip()
    if kind == "readiness-index":
        errors.append(
            f"{rel}: `kind: readiness-index` requires per-context files under {READINESS_DIR}/"
        )
    elif kind != "readiness":
        errors.append(f"{rel}: per-context index requires `kind: readiness`")

    valid_contexts = validate_context_ids(rel, contexts, errors)
    valid_keys = {key for key, _ in valid_contexts}

    preamble, blocks = split_blocks(text, 2)
    preamble_text = "\n".join(preamble)
    if level_values(preamble_text):
        errors.append(f"{rel}: multi-context index must not contain a global Level")
    if has_scores_table(preamble_text):
        errors.append(f"{rel}: multi-context index must not contain a global score table")

    sections: Dict[str, str] = {}
    for title, body in blocks:
        key = strip_emphasis(title).casefold()
        if key in valid_keys:
            if key in sections:
                errors.append(f"{rel}: duplicate H2 section for context `{title}`")
                continue
            sections[key] = body
            continue
        if level_values(body):
            errors.append(f"{rel}: multi-context index must not contain a global Level")
        if has_scores_table(body):
            errors.append(f"{rel}: multi-context index must not contain a global score table")

    for key, raw in valid_contexts:
        if key not in sections:
            errors.append(f"{rel}: context `{raw}` has no H2 section")
            continue
        body = sections[key]
        validate_context_report(body, rel, raw, 3, errors, warnings)
        line_count = len(body.splitlines())
        if line_count > READINESS_CONTEXT_BUDGET:
            warnings.append(
                f"{rel}: context `{raw}`: {line_count} lines (budget {READINESS_CONTEXT_BUDGET})"
            )

    return errors, warnings


def _validate_split(
    root: Path, text: str, layout: ReadinessLayout
) -> Tuple[List[str], List[str]]:
    errors: List[str] = []
    warnings: List[str] = []
    rel = READINESS_DOC

    meta = sdd_meta(text)
    kind = str(meta.get("kind", "")).strip()
    if kind != "readiness-index":
        errors.append(f"{rel}: split readiness layout requires `kind: readiness-index`")
    if not any(layout.contexts):
        errors.append(f"{rel}: split readiness layout requires a non-empty sdd.contexts list")
    valid_contexts = validate_context_ids(rel, layout.contexts, errors)

    if level_values(text):
        errors.append(f"{rel}: multi-context index must not contain a global Level")
    if has_scores_table(text):
        errors.append(f"{rel}: multi-context index must not contain a global score table")

    files_by_key: Dict[str, Tuple[str, str]] = {}
    for stem, file_rel in layout.context_files:
        if "<" in stem or ">" in stem or not CONTEXT_ID_RE.match(stem):
            errors.append(
                f"{file_rel}: invalid context file name `{stem}` (use letters, digits, dot, underscore, hyphen)"
            )
            continue
        key = stem.casefold()
        if key in files_by_key:
            errors.append(f"{rel}: duplicate context report for `{stem}`")
            continue
        files_by_key[key] = (stem, file_rel)

    declared_keys = {key for key, _ in valid_contexts}
    for key, raw in valid_contexts:
        if key not in files_by_key:
            errors.append(
                f"{rel}: context `{raw}` has no report file `{READINESS_DIR}/{raw}.md`"
            )

    for key, (stem, file_rel) in files_by_key.items():
        if key not in declared_keys:
            errors.append(f"{file_rel}: context `{stem}` is not listed in sdd.contexts")
        file_text = read_text(root / file_rel)
        file_meta = sdd_meta(file_text)
        file_kind = str(file_meta.get("kind", "")).strip()
        if file_kind != "readiness":
            errors.append(f"{file_rel}: context `{stem}`: kind must be `readiness`")
        scope = str(file_meta.get("scope", "")).strip()
        if scope.casefold() != stem.casefold():
            errors.append(
                f"{file_rel}: context `{stem}`: sdd.scope `{scope}` must match the file name `{stem}`"
            )
        validate_context_report(file_text, file_rel, stem, 2, errors, warnings)

    return errors, warnings


def validate_readiness(root: Path) -> Tuple[List[str], List[str]]:
    """Validate readiness layout and return ``(errors, warnings)``.

    Single-context reports keep their historical warning-only behavior. Both
    multi-context layouts are structural contracts and therefore use errors.
    """
    index_path = root / READINESS_DOC
    if not index_path.is_file():
        return [], []
    text = read_text(index_path)
    layout = detect_readiness_layout(root)
    if layout.layout == "split":
        return _validate_split(root, text, layout)
    if layout.layout == "index":
        return _validate_index(text, layout.contexts)
    return [], single_warnings(text)
