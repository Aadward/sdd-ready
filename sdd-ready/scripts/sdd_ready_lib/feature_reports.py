"""Structural validation for feature readiness reports."""
from __future__ import annotations

import re
from pathlib import Path
from typing import List, Tuple

from sdd_ready_lib.constants import FEATURES_DIR
from sdd_ready_lib.fsutil import read_text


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
        verdict_match = re.search(r"(?im)^\s*-\s*Verdict:\s*(.+)$", text)
        verdict_value = verdict_match.group(1).strip() if verdict_match else ""
        verdict_value = re.sub(r"^[*_`\s]+|[*_`\s]+$", "", verdict_value)
        if (
            not verdict_match
            or not re.match(r"(READY_WITH_ASSUMPTIONS|NOT_READY|READY)\b", verdict_value)
            or any(ch in verdict_value for ch in "/<|")
        ):
            warnings.append(
                f"{rel}: missing/invalid `- Verdict: <READY|READY_WITH_ASSUMPTIONS|NOT_READY>` (unfilled menus are invalid)"
            )
        if "## Gaps" not in text and "## 缺失" not in text:
            warnings.append(f"{rel}: missing `## Gaps` section")
        if "## Scores" not in text and "## 评分" not in text:
            warnings.append(f"{rel}: missing `## Scores` section")
        if "## Security-change gate" in text:
            normalized_text = re.sub(r"[^a-z0-9]", "", text.lower())
            required_rows = (
                "Activation/wiring",
                "Default state",
                "Role model",
                "Identity store",
                "Authority contract",
                "401 vs 403",
                "Client/test",
                "Credential storage",
            )
            missing_rows = [
                row
                for row in required_rows
                if re.sub(r"[^a-z0-9]", "", row.lower()) not in normalized_text
            ]
            if missing_rows:
                warnings.append(
                    f"{rel}: security gate is missing rows: {', '.join(missing_rows)}"
                )
            if "Scope/non-goal check" not in text:
                warnings.append(f"{rel}: security feature report is missing `Scope/non-goal check`")
    return errors, warnings
