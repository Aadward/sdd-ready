"""Structural validation for feature readiness reports.

Feature reports are point-in-time verdicts. ``check`` validates their shape and
that every cited source still resolves; it does not hash report sources in the
project manifest, so later source edits do not mark an assessment stale.
"""
from __future__ import annotations

import re
from pathlib import Path
from typing import Dict, List, Optional, Sequence, Set, Tuple

from sdd_ready_lib.constants import FEATURES_DIR, LANG_BY_EXT
from sdd_ready_lib.evidence import domain_layout_alternative, expand_sources
from sdd_ready_lib.frontmatter import sdd_meta
from sdd_ready_lib.fsutil import read_text
from sdd_ready_lib.markdown import (
    header_index,
    iter_unfenced_lines,
    normalize_label,
    split_sections,
    strip_emphasis,
    tables,
)

VERDICTS = ("READY", "READY_WITH_ASSUMPTIONS", "NOT_READY")
VERDICT_MENU_MESSAGE = (
    "missing/invalid `- Verdict: <READY|READY_WITH_ASSUMPTIONS|NOT_READY>` "
    "(unfilled menus are invalid)"
)
MENU_CHARS = "/<>|?"

SCORE_SECTION_KEYS = {"scores", "评分"}
ASSUMPTION_SECTION_KEYS = {"assumptions"}
GAP_SECTION_KEYS = {"gaps", "缺失"}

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

TEST_DIRS = {"test", "tests", "spec", "specs", "__tests__"}

# (label shown in diagnostics, normalized substring used to match a row)
CONTRACT_GATE_ROWS = (
    ("Snapshot vs incremental framing", "snapshotvsincremental"),
    ("Field mapping", "fieldmapping"),
    ("Normalization/fallback", "normalizationfallback"),
    ("Client state/reconnect", "clientstatereconnect"),
    ("Old/sibling endpoint retirement", "oldsiblingendpointretirement"),
    ("Test/manual assets", "testmanualassets"),
)
SECURITY_GATE_ROWS = (
    ("Activation/wiring", "activationwiring"),
    ("Default state", "defaultstate"),
    ("Role model", "rolemodel"),
    ("Identity store", "identitystore"),
    ("Authority contract", "authoritycontract"),
    ("401 vs 403", "401vs403"),
    ("Client/test", "clienttest"),
    ("Credential storage", "credentialstorage"),
)


def _section_key(value: str) -> str:
    """Normalize a section title while keeping the documented CJK aliases."""
    return re.sub(r"[^0-9a-z\u4e00-\u9fff]+", "", strip_emphasis(value).lower())


def _sections_by_key(text: str) -> Dict[str, List[str]]:
    found: Dict[str, List[str]] = {}
    for title, body in split_sections(text, 2):
        found.setdefault(_section_key(title), []).append(body)
    return found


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


def _is_unfilled_cell(value: str) -> bool:
    """Reject empty cells, ``<...>`` placeholders, and TODO/TBD markers."""
    value = strip_emphasis(value)
    if not value:
        return True
    if re.fullmatch(r"<.*>", value):
        return True
    return value.upper() in {"TODO", "TBD", "FIXME"}


def _is_unfilled_header(value: str) -> bool:
    value = strip_emphasis(value)
    return _is_unfilled_cell(value) or value == "?"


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
        if _is_unfilled_header(title):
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
        if value is None or _is_unfilled_header(value):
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


def _cell(row: Sequence[str], index: Optional[int]) -> str:
    if index is None or index >= len(row):
        return ""
    return row[index]


def _row_label(row: Sequence[str], index: Optional[int]) -> str:
    label = strip_emphasis(_cell(row, index))
    return label or "(unnamed row)"


def _header_error(
    rel: str,
    table_name: str,
    header: Sequence[str],
    required: Sequence[str],
    errors: List[str],
) -> Optional[Dict[str, int]]:
    indexes: Dict[str, int] = {}
    for label in required:
        index = header_index(list(header), label)
        if index is None:
            errors.append(
                f"{rel}: {table_name} table must have headers "
                + ", ".join(required)
            )
            return None
        indexes[label] = index
    return indexes


def _validate_scores(body: str, rel: str, errors: List[str]) -> Optional[str]:
    candidates = [
        (header, rows)
        for header, rows in tables(body)
        if header_index(header, "Dimension") is not None
        or header_index(header, "Score") is not None
    ]
    if not candidates:
        errors.append(f"{rel}: missing scores table with Dimension and Score headers")
        return None
    if len(candidates) > 1:
        errors.append(f"{rel}: duplicate scores tables")
        return None

    header, rows = candidates[0]
    indexes = _header_error(rel, "scores", header, SCORE_HEADERS, errors)
    if indexes is None:
        return None
    dimension_index = indexes["Dimension"]
    score_index = indexes["Score"]
    evidence_index = indexes["Evidence"]

    seen: Set[str] = set()
    verification: Optional[str] = None
    for row in rows:
        raw_dimension = _cell(row, dimension_index)
        key = normalize_label(strip_emphasis(raw_dimension))
        dimension = DIMENSION_BY_KEY.get(key)
        if dimension is None:
            errors.append(f"{rel}: unknown score row `{strip_emphasis(raw_dimension)}`")
            continue
        if dimension in seen:
            errors.append(f"{rel}: duplicate score row `{dimension}`")
            continue
        seen.add(dimension)
        score = strip_emphasis(_cell(row, score_index))
        if score not in {"0", "1", "2"}:
            errors.append(f"{rel}: score for `{dimension}` must be 0, 1, or 2")
        elif dimension == "Verification context":
            verification = score
        if _is_unfilled_cell(_cell(row, evidence_index)):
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
    indexes = _header_error(rel, table_name, header, required_headers, errors)
    if indexes is None:
        return
    id_index = indexes["ID"]
    for row in rows:
        row_label = _row_label(row, id_index)
        for label in required_headers:
            if _is_unfilled_cell(_cell(row, indexes[label])):
                errors.append(
                    f"{rel}: {table_name} table row `{row_label}`: empty {label}"
                )


def _is_code_source(rel: str) -> bool:
    language = LANG_BY_EXT.get(Path(rel).suffix.lower())
    return language is not None and language != "Markdown"


def _is_test_source(rel: str) -> bool:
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


def _validate_provenance(
    root: Path,
    rel: str,
    text: str,
    verification: Optional[str],
    errors: List[str],
    warnings: List[str],
) -> None:
    meta = sdd_meta(text)
    sources = meta.get("sources")
    if not isinstance(sources, list) or not any(str(item).strip() for item in sources):
        errors.append(f"{rel}: missing sdd.sources")
        return

    matched_files: Set[str] = set()
    for raw in sources:
        pattern = str(raw).strip()
        if not pattern:
            errors.append(f"{rel}: empty sdd.sources pattern")
            continue
        if "<" in pattern or ">" in pattern:
            errors.append(f"{rel}: unresolved placeholder in sdd.sources: `{pattern}`")
            continue
        files = expand_sources(root, [pattern])["files"]
        if not files:
            if domain_layout_alternative(root, pattern):
                continue
            errors.append(
                f"{rel}: missing source: sdd.sources pattern matches no files: `{pattern}`"
            )
            continue
        matched_files.update(files)

    if matched_files and not any(_is_code_source(item) for item in matched_files):
        errors.append(f"{rel}: sdd.sources has no code source")
    if (
        verification == "2"
        and matched_files
        and not any(_is_test_source(item) for item in matched_files)
    ):
        warnings.append(
            f"{rel}: Verification context is 2 but sdd.sources cites no test source"
        )


def _column_name(header_cell: str) -> str:
    key = normalize_label(header_cell)
    if key.startswith("decision"):
        return "Decision"
    if "status" in key or key.startswith("applies"):
        return "Status"
    if "evidence" in key or "satisfied" in key:
        return "Evidence"
    if key.startswith("ifunresolved"):
        return "If unresolved"
    return strip_emphasis(header_cell) or "cell"


def _validate_gate(
    rel: str,
    sections: Dict[str, List[str]],
    heading: str,
    section_prefix: str,
    required_rows: Sequence[Tuple[str, str]],
    errors: List[str],
) -> None:
    bodies: List[str] = []
    for key, items in sections.items():
        if key.startswith(section_prefix):
            bodies.extend(items)
    if not bodies:
        return
    if len(bodies) > 1:
        errors.append(f"{rel}: duplicate `## {heading}` sections")
        return

    candidates = [
        (header, rows, header_index(header, "Decision"))
        for header, rows in tables(bodies[0])
        if header_index(header, "Decision") is not None
    ]
    if not candidates:
        errors.append(f"{rel}: {heading.lower()} is missing its Decision table")
        return
    if len(candidates) > 1:
        errors.append(f"{rel}: {heading.lower()} has duplicate Decision tables")
        return

    header, rows, decision_index = candidates[0]
    assert decision_index is not None
    seen: Set[str] = set()
    for row in rows:
        raw_label = row[decision_index] if len(row) > decision_index else ""
        label = strip_emphasis(raw_label)
        label_key = normalize_label(label)
        matched: Optional[Tuple[str, str]] = None
        for display, anchor in required_rows:
            if anchor in label_key:
                matched = (display, anchor)
                break
        if matched is not None:
            seen.add(matched[1])
        shown_label = matched[0] if matched is not None else (label or "(unnamed row)")
        for index, header_cell in enumerate(header):
            value = row[index] if len(row) > index else ""
            if _is_unfilled_cell(value):
                errors.append(
                    f"{rel}: {heading.lower()} row `{shown_label}`: "
                    f"empty {_column_name(header_cell)}"
                )

    for display, anchor in required_rows:
        if anchor not in seen:
            errors.append(
                f"{rel}: {heading.lower()} is missing row `{display}`"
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
        sections = _sections_by_key(text)
        scores = _required_section(rel, sections, SCORE_SECTION_KEYS, "Scores", errors)
        verification: Optional[str] = None
        if scores is not None:
            verification = _validate_scores(scores, rel, errors)
        _validate_provenance(root, rel, text, verification, errors, warnings)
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
        _validate_gate(
            rel,
            sections,
            "Contract-change gate",
            "contractchangegate",
            CONTRACT_GATE_ROWS,
            errors,
        )
        _validate_gate(
            rel,
            sections,
            "Security-change gate",
            "securitychangegate",
            SECURITY_GATE_ROWS,
            errors,
        )
    return errors, warnings
