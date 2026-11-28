"""Contract for the ticket-09 design-final metrics and refresh/audit evidence.

This is an evidence contract, not a checker unit test.  It fails if the
historical report drops the required §9 metrics, if the two N/A results turn
into fabricated numbers, or if the refresh/audit evidence document loses its
commands, hashes, sample counts, or no-edit proof.
"""
from __future__ import annotations

import re
import sys
import unittest
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[1]
DOCS = REPO_ROOT / "docs"
HISTORICAL = DOCS / "historical-calibration-report.md"
EVIDENCE = DOCS / "validation-evidence-0.3.0.md"
CHANGELOG = DOCS / "skill-changelog-0.3.0.md"

if str(REPO_ROOT / "sdd-ready" / "scripts") not in sys.path:
    sys.path.insert(0, str(REPO_ROOT / "sdd-ready" / "scripts"))

from sdd_ready_lib.markdown import check_links  # noqa: E402  (path set above)


def read(path: Path) -> str:
    return path.read_text(encoding="utf-8")


class HistoricalDesignFinalMetricsTest(unittest.TestCase):
    """The historical report gains §9 metrics without rewriting its narrative."""

    def setUp(self) -> None:
        self.text = read(HISTORICAL)

    def test_design_final_metrics_section_exists(self) -> None:
        self.assertIn("## 5c. Design-final §9 metrics", self.text)

    def test_false_gap_rates_are_recorded_with_counts(self) -> None:
        section = self.text.split("## 5c. Design-final §9 metrics", 1)[1]
        for expected in (
            "13.6%",
            "18.2%",
            "4.5%",
            "7.1%",
            "3/22",
            "4.0/22",
            "1/14",
            "false gap",
        ):
            self.assertIn(expected, section, msg=f"missing false-gap evidence: {expected}")
        # The counting rule must be reproducible, not only the headline.
        self.assertIn("partial", section)
        self.assertIn("0.5", section)

    def test_time_to_assess_is_na_not_a_fabricated_time(self) -> None:
        section = self.text.split("## 5c. Design-final §9 metrics", 1)[1]
        self.assertIn("N/A — not reconstructible from existing artifacts", section)
        self.assertRegex(section, r"(?i)concurrent|mtime|shared batch|no start")
        # A bare numeric TTA would be fabricated; reject one.
        self.assertNotRegex(section, r"TTA\s*[:=]\s*\d+(?:\.\d+)?\s*(?:m|min|minutes)")

    def test_a_to_b_reassessment_is_na_with_zero_eligible(self) -> None:
        section = self.text.split("## 5c. Design-final §9 metrics", 1)[1]
        self.assertIn("N/A — 0 eligible cases", section)
        self.assertIn("eligible", section)
        self.assertIn("external", section.lower())
        self.assertNotIn("reassessment_success_rate = 0%", section)

    def test_existing_zero_false_ready_and_recall_conclusions_remain(self) -> None:
        self.assertIn("0 false READY", self.text)
        self.assertIn("~88%", self.text)
        self.assertIn("L2", self.text)


class ValidationEvidenceDocumentTest(unittest.TestCase):
    """Refresh and audit are proven with commands, hashes, counts, and limits."""

    def setUp(self) -> None:
        self.text = read(EVIDENCE)

    def test_refresh_experiment_records_before_after_and_stale_set(self) -> None:
        for expected in (
            "2f4b2d077e8bf87fca30502cd9b332fc45636d90ec2beebd10e0121462c21618",
            "10449470cde5c6732b6b15ffcdee3089614b293d109d48d31493dabac57ae7df",
            "18c976f12c3a27a59f8e1626e786206e0706e06e8f6b256515ff18fb05ead089",
            "9 stale",
            "docs/PROJECT.md",
            "docs/domain/clinic.md",
            "git diff --name-only",
            "No-op",
        ):
            self.assertIn(expected, self.text, msg=f"missing refresh evidence: {expected}")
        self.assertIn("0 errors / 0 warnings", self.text)

    def test_audit_experiment_records_sample_and_unchanged_tree(self) -> None:
        for expected in (
            "40 claims",
            "37 supported",
            "1 partial",
            "2 unverifiable",
            "seed 9",
            "git status --porcelain",
            "2f4b2d077e8bf87fca30502cd9b332fc45636d90ec2beebd10e0121462c21618",
        ):
            self.assertIn(expected, self.text, msg=f"missing audit evidence: {expected}")
        self.assertIn("6 anchor/source mismatches", self.text)

    def test_no_l3_claim_and_handoff_is_explicit(self) -> None:
        self.assertIn("L3", self.text)
        self.assertRegex(self.text, r"(?i)not claim|does not claim|L3 is not claimed")
        self.assertRegex(self.text, r"(?i)ticket 10")

    def test_relative_links_resolve(self) -> None:
        failures = check_links(REPO_ROOT, EVIDENCE, self.text)
        self.assertEqual(failures, [], msg="\n".join(failures))

    def test_no_secret_or_customer_data(self) -> None:
        lowered = self.text.lower()
        for needle in ("begin private key", "password=", "api_key=", "customer name"):
            self.assertNotIn(needle, lowered)
        self.assertNotRegex(self.text, r"ghp_[A-Za-z0-9]{20,}")

    def test_changelog_links_to_the_new_evidence(self) -> None:
        self.assertIn("validation-evidence-0.3.0.md", read(CHANGELOG))


if __name__ == "__main__":
    unittest.main()
