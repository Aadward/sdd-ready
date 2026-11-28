"""Shared section, table, score, and placeholder helpers for report validators.

Readiness and feature reports share one Markdown vocabulary: H2 sections with
the documented CJK aliases, pipe tables, 0/1/2 score cells, and filled/unfilled
cell rules. This module holds that vocabulary once; the validators own only
their report-specific rules.
"""
from __future__ import annotations

import re
from typing import Dict, List, Optional, Sequence, Set, Tuple

from sdd_ready_lib.markdown import (
    header_index,
    split_sections,
    strip_emphasis,
    tables,
)

SCORE_SECTION_KEYS = {"scores", "评分"}
GAP_SECTION_KEYS = {"gaps", "缺失"}
SCORE_VALUES = {"0", "1", "2"}
MENU_CHARS = "/<>|?"

Table = Tuple[List[str], List[List[str]]]


def section_key(value: str) -> str:
    """Normalize a section title while keeping the documented CJK aliases."""
    return re.sub(r"[^0-9a-z\u4e00-\u9fff]+", "", strip_emphasis(value).lower())


def sections_by_key(text: str) -> Dict[str, List[str]]:
    found: Dict[str, List[str]] = {}
    for title, body in split_sections(text, 2):
        found.setdefault(section_key(title), []).append(body)
    return found


def matching_sections(
    sections: Sequence[Tuple[str, str]], accepted: Set[str]
) -> List[Tuple[str, str]]:
    return [section for section in sections if section_key(section[0]) in accepted]


def is_unfilled_cell(value: str) -> bool:
    """Reject empty cells, ``<...>`` placeholders, and TODO/TBD/FIXME markers."""
    value = strip_emphasis(value)
    if not value:
        return True
    if re.fullmatch(r"<.*>", value):
        return True
    return value.upper() in {"TODO", "TBD", "FIXME"}


def is_unfilled_header(value: str) -> bool:
    return is_unfilled_cell(value) or strip_emphasis(value) == "?"


def is_filled(value: str) -> bool:
    """Readiness cells also treat a bare ``?`` as unfilled."""
    return not is_unfilled_cell(value) and strip_emphasis(value) != "?"


def has_list_content(body: str) -> bool:
    for line in body.splitlines():
        stripped = line.strip()
        if not stripped or stripped in {"-", "*", "+"}:
            continue
        return True
    return False


def header_positions(
    header: Sequence[str], required: Sequence[str]
) -> Optional[Dict[str, int]]:
    """Return ``label -> column`` for every required header, or ``None``."""
    positions: Dict[str, int] = {}
    for label in required:
        index = header_index(list(header), label)
        if index is None:
            return None
        positions[label] = index
    return positions


def require_header_positions(
    rel: str,
    table_name: str,
    header: Sequence[str],
    required: Sequence[str],
    errors: List[str],
) -> Optional[Dict[str, int]]:
    positions = header_positions(header, required)
    if positions is None:
        errors.append(
            f"{rel}: {table_name} table must have headers " + ", ".join(required)
        )
    return positions


def score_tables(body: str, *, require_both: bool = True) -> List[Table]:
    """Return score-table candidates.

    Readiness requires both headers before treating a table as a candidate so a
    partially shaped table is reported as missing. Feature reports use
    ``require_both=False`` so a partial table is reported as a bad header.
    """
    found: List[Table] = []
    for header, rows in tables(body):
        has_dimension = header_index(header, "Dimension") is not None
        has_score = header_index(header, "Score") is not None
        if require_both:
            matched = has_dimension and has_score
        else:
            matched = has_dimension or has_score
        if matched:
            found.append((header, rows))
    return found


def cell(row: Sequence[str], index: Optional[int]) -> str:
    if index is None or index >= len(row):
        return ""
    return row[index]


def row_label(row: Sequence[str], index: Optional[int]) -> str:
    label = strip_emphasis(cell(row, index))
    return label or "(unnamed row)"
