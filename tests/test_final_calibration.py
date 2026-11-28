"""Contract for the final 0.3.0 calibration report and its pointers.

This is an evidence contract, not a checker unit test. It fails if the final
report loses its required sections, silently mixes the F1-F3 core set with the
F4 extra sample, hides the F1 recall shortfall, or claims a passed calibration
or project L3 from B-only evidence.
"""
from __future__ import annotations

import re
import sys
import unittest
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[1]
DOCS = REPO_ROOT / "docs"
FINAL = DOCS / "final-calibration-0.3.0.md"
HISTORICAL = DOCS / "historical-calibration-report.md"
CHANGELOG = DOCS / "skill-changelog-0.3.0.md"
README = REPO_ROOT / "README.md"
TICKET = (
    REPO_ROOT
    / ".scratch"
    / "sdd-ready-v0.3-conformance"
    / "issues"
    / "10-final-skill-calibration-rerun.md"
)

if str(REPO_ROOT / "sdd-ready" / "scripts") not in sys.path:
    sys.path.insert(0, str(REPO_ROOT / "sdd-ready" / "scripts"))

from sdd_ready_lib.markdown import check_links  # noqa: E402  (path set above)


def read(path: Path) -> str:
    return path.read_text(encoding="utf-8")


class FinalCalibrationReportTest(unittest.TestCase):
    """The final report separates the core set from the extra sample."""

    def setUp(self) -> None:
        self.text = read(FINAL)

    def test_required_sections_exist_and_f4_is_separate(self) -> None:
        for heading in (
            "## 1. Freeze metadata",
            "## 2. Per-feature records",
            "### F1 — ",
            "### F2 — ",
            "### F3 — ",
            "### F4 — ",
            "## 3. F1–F3 core aggregate",
            "## 4. F4 extra security sample",
            "## 5. Design-final §9 metrics",
            "## 6. Calibration verdict and L3",
            "## 7. Limitations",
            "## 8. Follow-up",
            "## 9. Evidence index",
        ):
            self.assertIn(heading, self.text, msg=f"missing section: {heading}")
        core = self.text.split("## 3. F1–F3 core aggregate", 1)[1]
        core = core.split("## 4. F4 extra security sample", 1)[0]
        self.assertNotIn("| F4 |", core, msg="F4 leaked into the F1-F3 core table")

    def test_skill_sha_is_a_full_sha256(self) -> None:
        match = re.search(r"\| `SKILL\.md` SHA-256 \| `([0-9a-f]+)` \|", self.text)
        self.assertIsNotNone(match, msg="missing `SKILL.md` SHA-256 row")
        assert match is not None
        self.assertEqual(
            len(match.group(1)),
            64,
            msg="`SKILL.md` SHA-256 must be 64 hex characters",
        )

    def test_zero_false_ready_and_f1_recall_shortfall_are_explicit(self) -> None:
        for expected in (
            "0 false READY",
            "F1 recall shortfall",
            "52.5%",
            "45.0%",
            "7.5 percentage points",
            "48.8%",
            "below the 80% target",
        ):
            self.assertIn(expected, self.text, msg=f"missing result: {expected}")

    def test_arithmetic_is_recomputed_from_match_tables(self) -> None:
        for expected in (
            "4.5/8",
            "4.0/8",
            "5/6 = 83.3%",
            "3.5/4 = 87.5%",
            "4.5/5 = 90%",
            "6.0/9 = 66.7%",
            "8.0/9 = 88.9%",
            "6.5/9 = 72.2%",
            "addition error",
        ):
            self.assertIn(expected, self.text, msg=f"missing arithmetic: {expected}")
        # E1's stated 5.5/9 must appear only as the corrected error, never as the result.
        self.assertIn("5.5/9", self.text)
        self.assertRegex(self.text, r"(?i)5\.5/9[^\n]{0,240}addition error|addition error[^\n]{0,240}5\.5/9")

    def test_metrics_time_to_assess_and_reassessment_are_recorded(self) -> None:
        for expected in (
            "0/15 = 0.0%",
            "61 s",
            "243 s",
            "382 s",
            "~480 s",
            "N/A",
            "no A→B reassessment experiment",
        ):
            self.assertIn(expected, self.text, msg=f"missing metric: {expected}")

    def test_l3_is_not_achieved_and_calibration_is_not_passed(self) -> None:
        for expected in (
            "L3 is not achieved",
            "The calibration did not pass",
            "static dimensions remain L2",
        ):
            self.assertIn(expected, self.text, msg=f"missing verdict: {expected}")

    def test_no_l3_or_passed_calibration_claim(self) -> None:
        self.assertNotIn("L3 achieved", self.text)
        self.assertNotRegex(self.text, r"(?i)calibration (?:has )?passed")
        self.assertNotRegex(self.text, r"(?i)reaches L3|achieves L3|project is L3")

    def test_relative_links_resolve(self) -> None:
        failures = check_links(REPO_ROOT, FINAL, self.text)
        self.assertEqual(failures, [], msg="\n".join(failures))


class HistoricalReportBannerTest(unittest.TestCase):
    """The historical report gets a banner, not rewritten numbers."""

    def setUp(self) -> None:
        self.text = read(HISTORICAL)

    def test_top_banner_marks_the_report_historical_and_points_to_final(self) -> None:
        banner = self.text.split("## 1. Setup", 1)[0]
        for expected in (
            "Historical",
            "mixed v1–v4",
            "final-calibration-0.3.0.md",
        ):
            self.assertIn(expected, banner, msg=f"missing banner text: {expected}")

    def test_f2_baseline_correction_is_recorded(self) -> None:
        for expected in (
            "F2 baseline correction",
            "addd13a",
            "3885cc8",
        ):
            self.assertIn(expected, self.text, msg=f"missing correction: {expected}")

    def test_historical_numbers_are_preserved(self) -> None:
        for expected in ("13.6%", "18.2%", "~88%"):
            self.assertIn(expected, self.text, msg=f"historical number lost: {expected}")


class FinalCalibrationPointersTest(unittest.TestCase):
    """Changelog, README, and ticket 10 all point at the final result."""

    def test_changelog_and_readme_point_to_final_report(self) -> None:
        self.assertIn("final-calibration-0.3.0.md", read(CHANGELOG))
        self.assertIn("final-calibration-0.3.0.md", read(README))

    def test_ticket_is_resolved_with_result_and_limits(self) -> None:
        text = read(TICKET)
        self.assertIn("**Status:** resolved", text)
        self.assertIn("## Comments", text)
        self.assertIn("final-calibration-0.3.0.md", text)
        self.assertIn("0 false READY", text)
        self.assertIn("L3 is not achieved", text)


if __name__ == "__main__":
    unittest.main()
