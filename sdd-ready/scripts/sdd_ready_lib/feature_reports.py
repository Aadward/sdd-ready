"""Structural validation for feature readiness reports.

Feature reports are point-in-time verdicts. ``check`` validates their shape and
that every cited source still resolves; it does not hash report sources in the
project manifest, so later source edits do not mark an assessment stale.

Section/table vocabulary lives in :mod:`sdd_ready_lib.report_schema`; source
provenance and conditional gates have their own modules.
"""
from __future__ import annotations

import re
from pathlib import Path
from typing import Dict, List, Optional, Sequence, Set, Tuple

from sdd_ready_lib.constants import FEATURES_DIR
from sdd_ready_lib.feature_gates import (
    CONTRACT_GATE_ROWS,
    SECURITY_GATE_ROWS,
    validate_gate,
)
from sdd_ready_lib.feature_provenance import validate_provenance
from sdd_ready_lib.frontmatter import sdd_meta
from sdd_ready_lib.fsutil import read_text
from sdd_ready_lib.markdown import (
    header_index,
    iter_unfenced_lines,
    normalize_label,
    strip_emphasis,
    tables,
)
from sdd_ready_lib.report_schema import (
    GAP_SECTION_KEYS,
    MENU_CHARS,
    SCORE_SECTION_KEYS,
    SCORE_VALUES,
    cell,
    is_unfilled_cell,
    is_unfilled_header,
    require_header_positions,
    row_label,
    score_tables,
    sections_by_key,
)

VERDICTS = ("READY", "READY_WITH_ASSUMPTIONS", "NOT_READY")
VERDICT_MENU_MESSAGE = (
    "missing/invalid `- Verdict: <READY|READY_WITH_ASSUMPTIONS|NOT_READY>` "
    "(unfilled menus are invalid)"
)
ASSUMPTION_SECTION_KEYS = {"assumptions"}

FEATURE_DIMENSIONS = (
    "Requirement clarity",
    "Domain context",
    "Technical context",
    "Verification context",
    "Decision completeness",
)
DIMENSION_BY_KEY = {
    normalize_label(name): name for name in FEATURE_DIMENSIONS
}

SCORE_HEADERS = ("Dimension", "Score", "Evidence")
ASSUMPTION_HEADERS = ("ID", "Assumption", "Impact", "How verified")
GAP_HEADERS = (
    "ID",
    "Missing",
    "Target doc",
    "Why needed",
    "Blocking?",
    "Suggested question/source",
)


def _header_value(text: str, label: str) -> Optional[str]:
    """Return the first unfenced ``- Label: value`` line, or ``None``."""
    pattern = re.compile(
        r"^\s*(?:[-*]\s*)?[*_`]{0,2}\s*"
        + re.escape(label)
        + r"\s*[*_`]{0,2}\s*:\s*[*_`]{0,2}\s*(.*?)\s*$",
        re.IGNORECASE,
    )
    for _number, line in iter_unfenced_lines(text):
        match = pattern.match(line)
        if match:
            return match.group(1)
    return None


def _contains_menu(value: str) -> bool:
    return any(char in value for char in MENU_CHARS)


def _validate_header_lines(rel: str, text: str, errors: List[str]) -> Optional[str]:
    """Validate the four required header lines and return the verdict."""
    h1 = None
    for _number, line in iter_unfenced_lines(text):
        match = re.match(r"^#\s+(.+?)\s*$", line)
        if match:
            h1 = match.group(1)
            break
    if h1 is None:
        errors.append(f"{rel}: missing `# Feature Readiness: <feature>` H1")
    elif not h1.lower().startswith("feature readiness:"):
        errors.append(f"{rel}: H1 must start with `Feature Readiness:`")
    else:
        title = strip_emphasis(h1.split(":", 1)[1])
        if is_unfilled_header(title):
            errors.append(f"{rel}: unfilled feature name in H1")

    verdict: Optional[str] = None
    raw_verdict = _header_value(text, "Verdict")
    if raw_verdict is None:
        errors.append(f"{rel}: {VERDICT_MENU_MESSAGE}")
    else:
        value = strip_emphasis(raw_verdict)
        if _contains_menu(value) or value not in VERDICTS:
            errors.append(f"{rel}: {VERDICT_MENU_MESSAGE}")
        else:
            verdict = value

    for label in ("Contexts", "Scope/non-goal check", "Assessed at"):
        value = _header_value(text, label)
        if value is None or is_unfilled_header(value):
            errors.append(f"{rel}: missing/invalid `- {label}:`")
    return verdict


def _required_section(
    rel: str,
    sections: Dict[str, List[str]],
    keys: Set[str],
    heading: str,
    errors: List[str],
) -> Optional[str]:
    matches: List[str] = []
    for key in keys:
        matches.extend(sections.get(key, []))
    if not matches:
        errors.append(f"{rel}: missing `## {heading}` section")
        return None
    if len(matches) > 1:
        errors.append(f"{rel}: duplicate `## {heading}` sections")
        return None
    return matches[0]


def _validate_scores(body: str, rel: str, errors: List[str]) -> Optional[str]:
    candidates = score_tables(body, require_both=False)
    if not candidates:
        errors.append(f"{rel}: missing scores table with Dimension and Score headers")
        return None
    if len(candidates) > 1:
        errors.append(f"{rel}: duplicate scores tables")
        return None

    header, rows = candidates[0]
    indexes = require_header_positions(rel, "scores", header, SCORE_HEADERS, errors)
    if indexes is None:
        return None
    dimension_index = indexes["Dimension"]
    score_index = indexes["Score"]
    evidence_index = indexes["Evidence"]

    seen: Set[str] = set()
    verification: Optional[str] = None
    for row in rows:
        raw_dimension = cell(row, dimension_index)
        key = normalize_label(strip_emphasis(raw_dimension))
        dimension = DIMENSION_BY_KEY.get(key)
        if dimension is None:
            errors.append(f"{rel}: unknown score row `{strip_emphasis(raw_dimension)}`")
            continue
        if dimension in seen:
            errors.append(f"{rel}: duplicate score row `{dimension}`")
            continue
        seen.add(dimension)
        score = strip_emphasis(cell(row, score_index))
        if score not in SCORE_VALUES:
            errors.append(f"{rel}: score for `{dimension}` must be 0, 1, or 2")
        elif dimension == "Verification context":
            verification = score
        if is_unfilled_cell(cell(row, evidence_index)):
            errors.append(f"{rel}: empty Evidence for `{dimension}`")

    for dimension in FEATURE_DIMENSIONS:
        if dimension not in seen:
            errors.append(f"{rel}: missing score row `{dimension}`")
    return verification


def _validate_id_table(
    body: str,
    rel: str,
    table_name: str,
    required_headers: Sequence[str],
    errors: List[str],
) -> None:
    candidates = [
        (header, rows)
        for header, rows in tables(body)
        if header_index(header, "ID") is not None
    ]
    if not candidates:
        errors.append(
            f"{rel}: missing {table_name} table with headers "
            + ", ".join(required_headers)
        )
        return
    if len(candidates) > 1:
        errors.append(f"{rel}: duplicate {table_name} tables")
        return

    header, rows = candidates[0]
    indexes = require_header_positions(rel, table_name, header, required_headers, errors)
    if indexes is None:
        return
    id_index = indexes["ID"]
    for row in rows:
        label = row_label(row, id_index)
        for column in required_headers:
            if is_unfilled_cell(cell(row, indexes[column])):
                errors.append(
                    f"{rel}: {table_name} table row `{label}`: empty {column}"
                )


def check_feature_reports(root: Path) -> Tuple[List[str], List[str]]:
    errors: List[str] = []
    warnings: List[str] = []
    features_dir = root / FEATURES_DIR
    if not features_dir.is_dir():
        return errors, warnings
    for path in sorted(features_dir.glob("*/READINESS.md")):
        rel = path.relative_to(root).as_posix()
        text = read_text(path)
        if not text.strip():
            errors.append(f"{rel}: empty feature readiness report")
            continue
        _validate_header_lines(rel, text, errors)
        sections = sections_by_key(text)
        scores = _required_section(rel, sections, SCORE_SECTION_KEYS, "Scores", errors)
        verification: Optional[str] = None
        if scores is not None:
            verification = _validate_scores(scores, rel, errors)
        validate_provenance(root, rel, text, verification, errors)
        assumptions = _required_section(
            rel, sections, ASSUMPTION_SECTION_KEYS, "Assumptions", errors
        )
        if assumptions is not None:
            _validate_id_table(
                assumptions, rel, "assumptions", ASSUMPTION_HEADERS, errors
            )
        gaps = _required_section(rel, sections, GAP_SECTION_KEYS, "Gaps", errors)
        if gaps is not None:
            _validate_id_table(gaps, rel, "gaps", GAP_HEADERS, errors)
        validate_gate(
            rel,
            sections,
            "Contract-change gate",
            "contractchangegate",
            CONTRACT_GATE_ROWS,
            errors,
        )
        validate_gate(
            rel,
            sections,
            "Security-change gate",
            "securitychangegate",
            SECURITY_GATE_ROWS,
            errors,
        )
    return errors, warnings
