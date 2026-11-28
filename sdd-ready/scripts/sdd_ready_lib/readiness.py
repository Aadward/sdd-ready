"""Project readiness checks and per-context layout discovery.

A repository can publish readiness in three shapes:

* ``single``   - one legacy report with one global ``Level:`` line.
* ``index``    - one ``docs/sdd/READINESS.md`` with one H2 section per context.
* ``split``    - one index plus ``docs/sdd/readiness/<context>.md`` files.

Detection is explicit and ordered. Split files win over everything else; an
index with a non-empty ``sdd.contexts`` list is next; anything else remains a
single-context report for backward compatibility.
"""
from __future__ import annotations

import re
from pathlib import Path
from typing import Dict, List, NamedTuple, Optional, Sequence, Set, Tuple

from sdd_ready_lib.frontmatter import sdd_meta
from sdd_ready_lib.fsutil import read_text
from sdd_ready_lib.markdown import (
    header_index,
    iter_unfenced_lines,
    normalize_label,
    split_blocks,
    split_sections,
    strip_emphasis,
    tables,
)

READINESS_DOC = "docs/sdd/READINESS.md"
READINESS_DIR = "docs/sdd/readiness"
READINESS_CONTEXT_BUDGET = 100

READINESS_DIMENSIONS = (
    "Product",
    "Domain",
    "Architecture & technical",
    "Verification",
    "Retrieval & freshness",
    "Decision & autonomy",
)
DIMENSION_BY_KEY = {normalize_label(name): name for name in READINESS_DIMENSIONS}

SCORE_SECTION_KEYS = {"scores", "评分"}
CALIBRATION_SECTION_KEYS = {"calibration"}
GAP_SECTION_KEYS = {"blockinggaps", "gaps", "缺失"}

CONTEXT_ID_RE = re.compile(r"^[A-Za-z0-9._-]+$")
LEVEL_LINE_RE = re.compile(
    r"^\s*(?:#+\s*)?[*_`]*\s*Level:\s*[*_`]*\s*(.*?)\s*[*_`]*\s*$",
    re.IGNORECASE,
)
SINGLE_LEVEL_RE = re.compile(
    r"(?im)^\s*(?:#+\s*)?[*_`]*\s*Level:\s*[*_`]*\s*L[0-4]\b"
)
SINGLE_L3_RE = re.compile(
    r"(?im)^\s*(?:#+\s*)?[*_`]*\s*Level:\s*[*_`]*\s*L3\b"
)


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


def _level_values(text: str) -> List[str]:
    values: List[str] = []
    for _, line in iter_unfenced_lines(text):
        match = LEVEL_LINE_RE.match(line)
        if match:
            values.append(strip_emphasis(match.group(1)))
    return values


def _level_enum(value: str) -> Optional[str]:
    if any(char in value for char in "/<>|?"):
        return None
    match = re.match(r"^(L[0-4])\b", value.strip(), re.IGNORECASE)
    return match.group(1).upper() if match else None


def _has_scores_table(text: str) -> bool:
    for header, _rows in tables(text):
        if header_index(header, "Dimension") is not None and header_index(header, "Score") is not None:
            return True
    return False


def _validate_context_ids(rel: str, contexts: Sequence[str], errors: List[str]) -> List[Tuple[str, str]]:
    """Validate context ids and return ``(normalized, raw)`` pairs."""
    seen: Set[str] = set()
    valid: List[Tuple[str, str]] = []
    for raw in contexts:
        if not raw:
            errors.append(f"{rel}: empty context id in sdd.contexts")
            continue
        if "<" in raw or ">" in raw or not CONTEXT_ID_RE.match(raw):
            errors.append(
                f"{rel}: invalid context id `{raw}` (use letters, digits, dot, underscore, hyphen)"
            )
            continue
        key = raw.casefold()
        if key in seen:
            errors.append(f"{rel}: duplicate context id `{raw}` (context ids are case-insensitive)")
            continue
        seen.add(key)
        valid.append((key, raw))
    return valid


def _filled(value: str) -> bool:
    value = strip_emphasis(value)
    if not value:
        return False
    if re.fullmatch(r"<.*>", value):
        return False
    return value.upper() not in {"TODO", "TBD", "FIXME", "?"}


def _has_list_content(body: str) -> bool:
    for line in body.splitlines():
        stripped = line.strip()
        if not stripped or stripped in {"-", "*", "+"}:
            continue
        return True
    return False


def _section_key(value: str) -> str:
    """Normalize a section title while keeping the documented CJK aliases."""
    return re.sub(r"[^0-9a-z\u4e00-\u9fff]+", "", strip_emphasis(value).lower())


def _matching_sections(
    sections: Sequence[Tuple[str, str]], accepted: Set[str]
) -> List[Tuple[str, str]]:
    return [section for section in sections if _section_key(section[0]) in accepted]


def _validate_scores_body(body: str, prefix: str, errors: List[str]) -> None:
    candidates = [
        (header, rows)
        for header, rows in tables(body)
        if header_index(header, "Dimension") is not None
        and header_index(header, "Score") is not None
    ]
    if not candidates:
        errors.append(f"{prefix}: missing scores table with Dimension and Score headers")
        return
    if len(candidates) > 1:
        errors.append(f"{prefix}: duplicate scores tables")
        return

    header, rows = candidates[0]
    dimension_index = header_index(header, "Dimension")
    score_index = header_index(header, "Score")
    evidence_index = header_index(header, "Evidence")
    gap_index = header_index(header, "Gap")
    if evidence_index is None or gap_index is None:
        errors.append(
            f"{prefix}: scores table must have headers Dimension, Score, Evidence, Gap"
        )
        return
    assert dimension_index is not None and score_index is not None

    seen: Set[str] = set()
    for row in rows:
        if len(row) <= max(dimension_index, score_index, evidence_index, gap_index):
            errors.append(f"{prefix}: scores table has an incomplete row")
            continue
        raw_dimension = row[dimension_index]
        key = normalize_label(strip_emphasis(raw_dimension))
        dimension = DIMENSION_BY_KEY.get(key)
        if dimension is None:
            errors.append(f"{prefix}: unknown score row `{strip_emphasis(raw_dimension)}`")
            continue
        if key in seen:
            errors.append(f"{prefix}: duplicate score row `{dimension}`")
            continue
        seen.add(key)
        score = strip_emphasis(row[score_index])
        if score not in {"0", "1", "2"}:
            errors.append(f"{prefix}: score for `{dimension}` must be 0, 1, or 2")
        if not _filled(row[evidence_index]):
            errors.append(f"{prefix}: empty Evidence for `{dimension}`")
        if not _filled(row[gap_index]):
            errors.append(f"{prefix}: empty Gap for `{dimension}`")

    for dimension in READINESS_DIMENSIONS:
        if normalize_label(dimension) not in seen:
            errors.append(f"{prefix}: missing score row `{dimension}`")


def _validate_calibration_body(body: str, prefix: str, level: Optional[str], errors: List[str]) -> None:
    candidates = [
        (header, rows)
        for header, rows in tables(body)
        if header_index(header, "Feature") is not None
        and header_index(header, "Verdict") is not None
    ]
    if not candidates:
        errors.append(f"{prefix}: calibration table must have Feature and Verdict headers")
        return
    header, rows = candidates[0]
    if level == "L3":
        feature_index = header_index(header, "Feature")
        assert feature_index is not None
        filled_rows = sum(
            1 for row in rows if len(row) > feature_index and _filled(row[feature_index])
        )
        if filled_rows < 3:
            errors.append(f"{prefix}: L3 context needs at least 3 calibration rows")


def _validate_context_report(
    text: str,
    rel: str,
    context: str,
    heading_level: int,
    errors: List[str],
    warnings: List[str],
) -> None:
    prefix = f"{rel}: context `{context}`"
    marker = "#" * heading_level

    levels = _level_values(text)
    level: Optional[str] = None
    if not levels:
        errors.append(f"{prefix}: missing `Level: L0..L4`")
    else:
        if len(levels) > 1:
            errors.append(f"{prefix}: multiple `Level:` lines")
        level = _level_enum(levels[0])
        if level is None:
            errors.append(f"{prefix}: Level must be L0..L4")

    sections = split_sections(text, heading_level)

    score_sections = _matching_sections(sections, SCORE_SECTION_KEYS)
    if not score_sections:
        errors.append(f"{prefix}: missing `{marker} Scores` section")
    elif len(score_sections) > 1:
        errors.append(f"{prefix}: duplicate `{marker} Scores` sections")
    else:
        _validate_scores_body(score_sections[0][1], prefix, errors)

    calibration_sections = _matching_sections(sections, CALIBRATION_SECTION_KEYS)
    if not calibration_sections:
        errors.append(f"{prefix}: missing `{marker} Calibration` section")
    elif len(calibration_sections) > 1:
        errors.append(f"{prefix}: duplicate `{marker} Calibration` sections")
    else:
        _validate_calibration_body(
            calibration_sections[0][1], prefix, level, errors
        )

    gap_sections = _matching_sections(sections, GAP_SECTION_KEYS)
    if not gap_sections:
        errors.append(f"{prefix}: missing `{marker} Blocking gaps` section")
    elif len(gap_sections) > 1:
        errors.append(f"{prefix}: duplicate `{marker} Blocking gaps` sections")
    elif not _has_list_content(gap_sections[0][1]):
        errors.append(f"{prefix}: blocking gaps section is empty")

    if level == "L3" and "false READY" not in text:
        warnings.append(
            f"{prefix}: L3 requires an explicit zero-false-READY calibration gate"
        )


def _single_warnings(text: str) -> List[str]:
    warnings: List[str] = []
    if not SINGLE_LEVEL_RE.search(text):
        warnings.append(f"{READINESS_DOC}: missing/invalid `Level: L0..L4`")
    if SINGLE_L3_RE.search(text) and "false READY" not in text:
        warnings.append(
            f"{READINESS_DOC}: L3 requires an explicit zero-false-READY calibration gate"
        )
    return warnings


def check_readiness(rel: str, text: str) -> List[str]:
    """Legacy compatibility wrapper for a single-context readiness report."""
    if rel != READINESS_DOC:
        return []
    return _single_warnings(text)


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

    valid_contexts = _validate_context_ids(rel, contexts, errors)
    valid_keys = {key for key, _ in valid_contexts}

    preamble, blocks = split_blocks(text, 2)
    preamble_text = "\n".join(preamble)
    if _level_values(preamble_text):
        errors.append(f"{rel}: multi-context index must not contain a global Level")
    if _has_scores_table(preamble_text):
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
        if _level_values(body):
            errors.append(f"{rel}: multi-context index must not contain a global Level")
        if _has_scores_table(body):
            errors.append(f"{rel}: multi-context index must not contain a global score table")

    for key, raw in valid_contexts:
        if key not in sections:
            errors.append(f"{rel}: context `{raw}` has no H2 section")
            continue
        body = sections[key]
        _validate_context_report(body, rel, raw, 3, errors, warnings)
        line_count = len(body.splitlines())
        if line_count > READINESS_CONTEXT_BUDGET:
            warnings.append(
                f"{rel}: context `{raw}`: {line_count} lines (budget {READINESS_CONTEXT_BUDGET})"
            )

    return errors, warnings


def _validate_split(root: Path, text: str, layout: ReadinessLayout) -> Tuple[List[str], List[str]]:
    errors: List[str] = []
    warnings: List[str] = []
    rel = READINESS_DOC

    meta = sdd_meta(text)
    kind = str(meta.get("kind", "")).strip()
    if kind != "readiness-index":
        errors.append(f"{rel}: split readiness layout requires `kind: readiness-index`")
    if not any(layout.contexts):
        errors.append(f"{rel}: split readiness layout requires a non-empty sdd.contexts list")
    valid_contexts = _validate_context_ids(rel, layout.contexts, errors)

    if _level_values(text):
        errors.append(f"{rel}: multi-context index must not contain a global Level")
    if _has_scores_table(text):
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
        _validate_context_report(file_text, file_rel, stem, 2, errors, warnings)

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
    return [], _single_warnings(text)
