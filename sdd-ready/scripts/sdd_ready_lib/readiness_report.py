"""Readiness report sections: levels, score tables, calibration, warnings."""
from __future__ import annotations

import re
from typing import List, Optional, Sequence, Set, Tuple

from sdd_ready_lib.markdown import (
    header_index,
    iter_unfenced_lines,
    normalize_label,
    split_sections,
    strip_emphasis,
    tables,
)
from sdd_ready_lib.report_schema import (
    GAP_SECTION_KEYS,
    SCORE_SECTION_KEYS,
    SCORE_VALUES,
    has_list_content,
    header_positions,
    is_filled,
    matching_sections,
    score_tables,
)

READINESS_DOC = "docs/sdd/READINESS.md"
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

CALIBRATION_SECTION_KEYS = {"calibration"}
READINESS_GAP_SECTION_KEYS = GAP_SECTION_KEYS | {"blockinggaps"}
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


def level_values(text: str) -> List[str]:
    values: List[str] = []
    for _, line in iter_unfenced_lines(text):
        match = LEVEL_LINE_RE.match(line)
        if match:
            values.append(strip_emphasis(match.group(1)))
    return values


def level_enum(value: str) -> Optional[str]:
    if any(char in value for char in "/<>|?"):
        return None
    match = re.match(r"^(L[0-4])\b", value.strip(), re.IGNORECASE)
    return match.group(1).upper() if match else None


def has_scores_table(text: str) -> bool:
    return bool(score_tables(text))


def validate_context_ids(
    rel: str, contexts: Sequence[str], errors: List[str]
) -> List[Tuple[str, str]]:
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


def validate_scores_body(body: str, prefix: str, errors: List[str]) -> None:
    candidates = score_tables(body)
    if not candidates:
        errors.append(f"{prefix}: missing scores table with Dimension and Score headers")
        return
    if len(candidates) > 1:
        errors.append(f"{prefix}: duplicate scores tables")
        return

    header, rows = candidates[0]
    positions = header_positions(header, ("Dimension", "Score", "Evidence", "Gap"))
    if positions is None:
        errors.append(
            f"{prefix}: scores table must have headers Dimension, Score, Evidence, Gap"
        )
        return

    dimension_index = positions["Dimension"]
    score_index = positions["Score"]
    evidence_index = positions["Evidence"]
    gap_index = positions["Gap"]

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
        if score not in SCORE_VALUES:
            errors.append(f"{prefix}: score for `{dimension}` must be 0, 1, or 2")
        if not is_filled(row[evidence_index]):
            errors.append(f"{prefix}: empty Evidence for `{dimension}`")
        if not is_filled(row[gap_index]):
            errors.append(f"{prefix}: empty Gap for `{dimension}`")

    for dimension in READINESS_DIMENSIONS:
        if normalize_label(dimension) not in seen:
            errors.append(f"{prefix}: missing score row `{dimension}`")


def validate_calibration_body(
    body: str, prefix: str, level: Optional[str], errors: List[str]
) -> None:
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
            1 for row in rows if len(row) > feature_index and is_filled(row[feature_index])
        )
        if filled_rows < 3:
            errors.append(f"{prefix}: L3 context needs at least 3 calibration rows")


def validate_context_report(
    text: str,
    rel: str,
    context: str,
    heading_level: int,
    errors: List[str],
    warnings: List[str],
) -> None:
    prefix = f"{rel}: context `{context}`"
    marker = "#" * heading_level

    levels = level_values(text)
    level: Optional[str] = None
    if not levels:
        errors.append(f"{prefix}: missing `Level: L0..L4`")
    else:
        if len(levels) > 1:
            errors.append(f"{prefix}: multiple `Level:` lines")
        level = level_enum(levels[0])
        if level is None:
            errors.append(f"{prefix}: Level must be L0..L4")

    sections = split_sections(text, heading_level)

    score_sections = matching_sections(sections, SCORE_SECTION_KEYS)
    if not score_sections:
        errors.append(f"{prefix}: missing `{marker} Scores` section")
    elif len(score_sections) > 1:
        errors.append(f"{prefix}: duplicate `{marker} Scores` sections")
    else:
        validate_scores_body(score_sections[0][1], prefix, errors)

    calibration_sections = matching_sections(sections, CALIBRATION_SECTION_KEYS)
    if not calibration_sections:
        errors.append(f"{prefix}: missing `{marker} Calibration` section")
    elif len(calibration_sections) > 1:
        errors.append(f"{prefix}: duplicate `{marker} Calibration` sections")
    else:
        validate_calibration_body(calibration_sections[0][1], prefix, level, errors)

    gap_sections = matching_sections(sections, READINESS_GAP_SECTION_KEYS)
    if not gap_sections:
        errors.append(f"{prefix}: missing `{marker} Blocking gaps` section")
    elif len(gap_sections) > 1:
        errors.append(f"{prefix}: duplicate `{marker} Blocking gaps` sections")
    elif not has_list_content(gap_sections[0][1]):
        errors.append(f"{prefix}: blocking gaps section is empty")

    if level == "L3" and "false READY" not in text:
        warnings.append(
            f"{prefix}: L3 requires an explicit zero-false-READY calibration gate"
        )


def single_warnings(text: str) -> List[str]:
    warnings: List[str] = []
    if not SINGLE_LEVEL_RE.search(text):
        warnings.append(f"{READINESS_DOC}: missing/invalid `Level: L0..L4`")
    if SINGLE_L3_RE.search(text) and "false READY" not in text:
        warnings.append(
            f"{READINESS_DOC}: L3 requires an explicit zero-false-READY calibration gate"
        )
    return warnings
