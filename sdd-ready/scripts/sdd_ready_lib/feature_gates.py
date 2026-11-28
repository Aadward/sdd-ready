"""Conditional contract/security gate validation for feature reports."""
from __future__ import annotations

from typing import Dict, List, Optional, Sequence, Set, Tuple

from sdd_ready_lib.markdown import (
    header_index,
    normalize_label,
    strip_emphasis,
    tables,
)
from sdd_ready_lib.report_schema import is_unfilled_cell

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


def validate_gate(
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
            if is_unfilled_cell(value):
                errors.append(
                    f"{rel}: {heading.lower()} row `{shown_label}`: "
                    f"empty {_column_name(header_cell)}"
                )

    for display, anchor in required_rows:
        if anchor not in seen:
            errors.append(f"{rel}: {heading.lower()} is missing row `{display}`")
