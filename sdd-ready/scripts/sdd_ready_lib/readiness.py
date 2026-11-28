"""Project readiness document checks.

This module owns only the readiness-specific rules. Per-context readiness
layouts belong here in a later change, not in the command orchestrator.
"""
from __future__ import annotations

import re
from typing import List

READINESS_DOC = "docs/sdd/READINESS.md"


def check_readiness(rel: str, text: str) -> List[str]:
    warnings: List[str] = []
    if rel != READINESS_DOC:
        return warnings
    if not re.search(r"(?im)^\s*(?:#+\s*)?[*_`]*\s*Level:\s*[*_`]*\s*L[0-4]\b", text):
        warnings.append(f"{rel}: missing/invalid `Level: L0..L4`")
    if re.search(r"(?im)^\s*(?:#+\s*)?[*_`]*\s*Level:\s*[*_`]*\s*L3\b", text) and "false READY" not in text:
        warnings.append(f"{rel}: L3 requires an explicit zero-false-READY calibration gate")
    return warnings
