"""Executable single-source-of-truth contract for the active readiness docs.

The installable skill (`sdd-ready/`) repeats a small number of rules across the
entry skill, references, templates, READMEs, and the helper checker. This module
turns the canonical values and rules into assertions so the copies cannot drift
silently again.

Scope is deliberately an allowlist:

* ``sdd-ready/SKILL.md`` and ``sdd-ready/README.md``
* ``sdd-ready/references/*.md``
* ``sdd-ready/assets/templates/*.md``
* the repository ``README.md`` and ``docs/downstream/README.md``

Historical documents (``docs/design*.md``, changelogs, pilot/calibration
reports, research notes) and ``tests/fixtures/**`` intentionally keep old
values, menu placeholders, or bad examples. They are excluded from the
forbidden-phrase scans; the historical design docs are only checked for an
explicit "this is history, current skill is 0.3.0" banner.

The tests also include negative cases so a bad regular expression cannot make a
forbidden-phrase check pass by accident.
"""
from __future__ import annotations

import json
import re
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from typing import Dict, Iterable, List, Mapping, Tuple

REPO_ROOT = Path(__file__).resolve().parents[1]
SKILL_DIR = REPO_ROOT / "sdd-ready"
SCRIPTS_DIR = SKILL_DIR / "scripts"
SKILL_MD = SKILL_DIR / "SKILL.md"
ARTIFACT_SPEC = SKILL_DIR / "references" / "artifact-spec.md"
REFRESH_MD = SKILL_DIR / "references" / "refresh.md"
READINESS_MD = SKILL_DIR / "references" / "readiness.md"
FEATURE_READINESS_MD = SKILL_DIR / "references" / "feature-readiness.md"
OPENSPEC_ADAPTER = SKILL_DIR / "references" / "openspec-adapter.md"
QUESTION_PROTOCOL = SKILL_DIR / "references" / "question-protocol.md"
TEMPLATES_DIR = SKILL_DIR / "assets" / "templates"
UNKNOWNS_TEMPLATE = TEMPLATES_DIR / "UNKNOWNS.md"
AUTONOMY_TEMPLATE = TEMPLATES_DIR / "AUTONOMY.md"
FEATURE_TEMPLATE = TEMPLATES_DIR / "FEATURE_READINESS.md"
READINESS_TEMPLATE = TEMPLATES_DIR / "READINESS.md"
AGENTS_TEMPLATE = TEMPLATES_DIR / "AGENTS.md"
DOWNSTREAM_README = REPO_ROOT / "docs" / "downstream" / "README.md"
DESIGN_FINAL = REPO_ROOT / "docs" / "design-final.md"
DESIGN = REPO_ROOT / "docs" / "design.md"

if str(SCRIPTS_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPTS_DIR))

import sdd_ready_lib  # noqa: E402  (path set above)
from sdd_ready_lib.constants import (  # noqa: E402  (path set above)
    BUDGETS,
    UNKNOWNS_OPEN_BUDGET,
)

FIXTURES_ROOT = REPO_ROOT / "tests" / "fixtures"


def read(path: Path) -> str:
    return path.read_text(encoding="utf-8")


def run_check_json(root: Path, *extra: str) -> Tuple[int, Dict[str, object]]:
    """Run the public ``check --json`` command and return its exit code and payload."""
    result = subprocess.run(
        [
            sys.executable,
            str(SCRIPTS_DIR / "sdd_ready.py"),
            "check",
            "--root",
            str(root),
            "--json",
            *extra,
        ],
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace",
        timeout=60,
    )
    return result.returncode, json.loads(result.stdout)


def active_documents() -> Dict[str, str]:
    """Return the active installable docs and root READMEs by display name."""
    documents: Dict[str, str] = {
        "sdd-ready/SKILL.md": read(SKILL_MD),
        "sdd-ready/README.md": read(SKILL_DIR / "README.md"),
        "README.md": read(REPO_ROOT / "README.md"),
        "docs/downstream/README.md": read(DOWNSTREAM_README),
    }
    for directory in (SKILL_DIR / "references", TEMPLATES_DIR):
        for path in sorted(directory.glob("*.md")):
            documents[path.relative_to(REPO_ROOT).as_posix()] = read(path)
    return documents


def assert_phrase_absent(
    pattern: str,
    documents: Mapping[str, str],
    *,
    flags: int = re.IGNORECASE,
) -> None:
    """Fail with every matching document when ``pattern`` appears."""
    compiled = re.compile(pattern, flags)
    matches: List[str] = []
    for name, text in documents.items():
        for match in compiled.finditer(text):
            line = text.count("\n", 0, match.start()) + 1
            matches.append(f"{name}:{line}: {match.group(0)!r}")
    if matches:
        raise AssertionError("forbidden phrase(s):\n" + "\n".join(matches))


def assert_phrase_present(pattern: str, text: str, *, flags: int = re.IGNORECASE) -> None:
    if not re.search(pattern, text, flags):
        raise AssertionError(f"expected phrase matching {pattern!r}")


def yaml_blocks(text: str) -> List[List[str]]:
    """Return top-level frontmatter plus every fenced block as line lists."""
    lines = text.splitlines()
    blocks: List[List[str]] = []
    if lines and lines[0].strip() == "---":
        for index in range(1, len(lines)):
            if lines[index].strip() == "---":
                blocks.append(lines[1:index])
                break

    current: List[str] | None = None
    for line in lines:
        if line.lstrip().startswith("```"):
            if current is None:
                current = []
            else:
                blocks.append(current)
                current = None
            continue
        if current is not None:
            current.append(line)
    return blocks


def fenced_yaml_sources(text: str) -> List[str]:
    """Collect ``sdd.sources`` list entries from frontmatter or fenced YAML.

    The reference contains a fenced report template; the template file starts
    with frontmatter. This only reads list items below a top-level ``sources:``
    key and avoids a YAML dependency.
    """
    entries: List[str] = []
    for block in yaml_blocks(text):
        in_sources = False
        sources_indent = 0
        for line in block:
            heading = re.match(r"^(\s*)sources:\s*$", line)
            if heading:
                in_sources = True
                sources_indent = len(heading.group(1))
                continue
            if not in_sources:
                continue
            item = re.match(r"^(\s*)-\s+(.+)$", line)
            if item and len(item.group(1)) > sources_indent:
                entries.append(item.group(2).strip())
                continue
            if line.strip():
                in_sources = False
    return entries


def package_versions() -> Dict[str, str]:
    skill_text = read(SKILL_MD)
    version_match = re.search(r"(?m)^\s+version:\s*\"([^\"]+)\"", skill_text)
    return {
        "SKILL.md metadata.version": version_match.group(1) if version_match else "<missing>",
        "sdd_ready_lib.__version__": sdd_ready_lib.__version__,
    }


class UnknownsCapacityTest(unittest.TestCase):
    """One capacity: 30 open questions, 160 lines, shared by template/checker."""

    def test_shared_capacity_constants(self) -> None:
        self.assertEqual(BUDGETS["docs/sdd/UNKNOWNS.md"], 160)
        self.assertEqual(UNKNOWNS_OPEN_BUDGET, 30)

    def test_template_mirrors_the_capacity(self) -> None:
        template = read(UNKNOWNS_TEMPLATE)
        self.assertIn("30 open", template)
        self.assertIn("160 lines", template)

    def test_artifact_spec_is_canonical(self) -> None:
        spec = read(ARTIFACT_SPEC)
        self.assertIn("30 open (160 lines)", spec)

    def test_no_active_document_repeats_the_old_capacity(self) -> None:
        assert_phrase_absent(r"≤\s*100\s*open|\b100\s+open\b", active_documents())

    def test_forbidden_phrase_helper_can_fail(self) -> None:
        with self.assertRaises(AssertionError):
            assert_phrase_absent(r"≤\s*100\s*open", {"synthetic": "Keep ≤100 open."})

    def test_check_warns_at_the_shared_open_question_budget(self) -> None:
        """Public seam: the checker reads the constant and reports ``budget 30``."""
        entries = "\n\n".join(
            f"### Q-{index:03d}: question {index}\n- Status: open\n- Blocking: no"
            for index in range(1, 32)
        )
        with tempfile.TemporaryDirectory(prefix="sdd-ready-unknowns-") as location:
            root = Path(location)
            unknowns = root / "docs" / "sdd" / "UNKNOWNS.md"
            unknowns.parent.mkdir(parents=True)
            unknowns.write_text("# Unknowns\n\n" + entries + "\n", encoding="utf-8")
            returncode, payload = run_check_json(root, "--allow-missing")
        self.assertEqual(returncode, 0)
        combined = "\n".join(payload["warnings"])
        self.assertIn("31 open questions", combined)
        self.assertIn("budget 30", combined)


class AutonomyOwnershipTest(unittest.TestCase):
    """A creates one assumed policy; after confirmation it is human-owned."""

    def test_artifact_spec_defines_bootstrap_creation_and_handover(self) -> None:
        spec = read(ARTIFACT_SPEC)
        self.assertIn("At bootstrap", spec)
        self.assertIn("confidence: assumed", spec)
        self.assertIn("human-owned", spec)
        self.assertIn("never edits confirmed content", spec)

    def test_refresh_ownership_row_describes_the_handover(self) -> None:
        refresh = read(REFRESH_MD)
        self.assertIn("initial assumed policy", refresh)
        self.assertIn("never edits confirmed content", refresh)
        self.assertNotRegex(refresh, r"\|\s*AUTONOMY\s*\|\s*Human\s*\|\s*Do not auto-change")

    def test_template_starts_assumed_and_marks_confirmed_content_off_limits(self) -> None:
        template = read(AUTONOMY_TEMPLATE)
        self.assertIn("confidence: assumed", template)
        self.assertNotIn("confidence: decided", template)
        self.assertIn("human confirmation", template)
        self.assertIn("do not auto-change confirmed content", template)

    def test_skill_hard_rule_keeps_confirmed_autonomy_off_limits(self) -> None:
        skill = read(SKILL_MD)
        self.assertIn("confirmed `AUTONOMY`", skill)
        self.assertRegex(skill, r"never\s+edits?\s+confirmed")


def assert_no_request_source(entries: Iterable[str]) -> None:
    offenders = [entry for entry in entries if "REQUEST.md" in entry]
    if offenders:
        raise AssertionError(f"REQUEST.md must not be a default source: {offenders}")


class FrameworkBoundaryTest(unittest.TestCase):
    """B never names, requires, or recommends a framework, even as optional."""

    def test_feature_readiness_owns_the_single_b_rule(self) -> None:
        text = read(FEATURE_READINESS_MD)
        self.assertRegex(
            text,
            r"(?i)never\s+(?:names?|names, requires, or recommends)[^\n]*OpenSpec",
        )

    def test_skill_mirrors_the_rule_without_the_optional_mention_loophole(self) -> None:
        skill = read(SKILL_MD)
        self.assertIn("B never names, requires, or recommends", skill)
        self.assertNotIn("Naming one only to say it is optional", skill)

    def test_adapter_points_to_the_b_rule(self) -> None:
        adapter = read(OPENSPEC_ADAPTER)
        self.assertIn("feature-readiness.md#what-b-must-not-do", adapter)

    def test_feature_report_template_does_not_name_a_framework(self) -> None:
        self.assertNotIn("OpenSpec", read(FEATURE_TEMPLATE))

    def test_optional_mention_loophole_is_gone_from_active_docs(self) -> None:
        assert_phrase_absent(
            r"Naming one only to say it is optional",
            active_documents(),
        )


class RequestProvenanceTest(unittest.TestCase):
    """Feature text is the input; REQUEST.md is optional, never a default source."""

    def test_default_source_lists_do_not_cite_request(self) -> None:
        for path in (FEATURE_READINESS_MD, FEATURE_TEMPLATE):
            sources = fenced_yaml_sources(read(path))
            self.assertTrue(sources, msg=f"{path.name} should contain a fenced sources list")
            assert_no_request_source(sources)

    def test_request_is_documented_as_optional_if_mentioned(self) -> None:
        text = read(FEATURE_READINESS_MD)
        for line_number, line in enumerate(text.splitlines(), start=1):
            if "REQUEST.md" not in line:
                continue
            self.assertIn(
                "optional",
                line.lower(),
                msg=f"feature-readiness.md:{line_number} mentions REQUEST.md without 'optional'",
            )

    def test_negative_request_source_helper_can_fail(self) -> None:
        with self.assertRaises(AssertionError):
            assert_no_request_source(["docs/sdd/features/<id>/REQUEST.md"])


class VersionReferenceTest(unittest.TestCase):
    """The installable skill and active READMEs say 0.3.0; history is labeled."""

    def test_installable_package_versions_agree(self) -> None:
        versions = package_versions()
        self.assertEqual(set(versions.values()), {"0.3.0"}, msg=versions)

    def test_root_readme_reports_the_current_version(self) -> None:
        readme = read(REPO_ROOT / "README.md")
        self.assertIn("0.3.0", readme)
        self.assertNotRegex(readme, r"\bv0\.2\b")

    def test_downstream_readme_reports_the_current_version(self) -> None:
        self.assertIn("0.3.0", read(DOWNSTREAM_README))

    def test_active_documents_have_no_stale_version(self) -> None:
        assert_phrase_absent(r"\bv0\.2\b", active_documents())

    def test_historical_design_docs_carry_an_explicit_version_banner(self) -> None:
        for path in (DESIGN, DESIGN_FINAL):
            text = read(path)
            self.assertIn("0.3.0", text, msg=f"{path.name} needs a current-version banner")
            self.assertRegex(
                text,
                r"历史|historical|superseded|已被.*取代",
                msg=f"{path.name} needs a historical marker next to the banner",
            )
            self.assertRegex(
                text,
                r"v0\.2|0\.2",
                msg=f"{path.name} should state the baseline it describes",
            )


class ArchitectureDecisionsContractTest(unittest.TestCase):
    """L3 requires the content; the files stay optional and mergeable."""

    def test_artifact_spec_states_content_required_files_mergeable(self) -> None:
        spec = read(ARTIFACT_SPEC)
        self.assertRegex(spec, r"For L3, the \*\*content\*\* of `ARCHITECTURE` and `DECISIONS` is required")
        self.assertIn("The files are optional and may be merged", spec)
        self.assertIn("warning does not invalidate a merged layout", spec)

    def test_readiness_reference_mirrors_the_contract(self) -> None:
        readiness = read(READINESS_MD)
        self.assertRegex(readiness, r"L3 requires (?:the )?`?ARCHITECTURE`? and `?DECISIONS`? content")
        self.assertIn("The files are optional and may be merged", readiness)
        self.assertIn("warning is intentional", readiness)

    def test_check_warns_but_does_not_fail_when_optional_docs_are_merged(self) -> None:
        with tempfile.TemporaryDirectory(prefix="sdd-ready-optional-docs-") as location:
            root = Path(location) / "clean"
            shutil.copytree(str(FIXTURES_ROOT / "clean"), str(root))
            (root / "docs" / "ARCHITECTURE.md").unlink()
            (root / "docs" / "DECISIONS.md").unlink()
            returncode, payload = run_check_json(root)
        self.assertEqual(returncode, 0)
        self.assertEqual(payload["errors"], [])
        self.assertIn("docs/ARCHITECTURE.md: optional doc missing", payload["warnings"])
        self.assertIn("docs/DECISIONS.md: optional doc missing", payload["warnings"])

    def test_output_lists_mark_the_merge_exception(self) -> None:
        for path in (SKILL_MD, SKILL_DIR / "README.md"):
            text = read(path)
            self.assertRegex(
                text,
                r"docs/ARCHITECTURE\.md[^\n]*merged",
                msg=f"{path.name} must mark ARCHITECTURE as mergeable",
            )
            self.assertRegex(
                text,
                r"docs/DECISIONS\.md[^\n]*merged",
                msg=f"{path.name} must mark DECISIONS as mergeable",
            )


class L3ZeroFalseReadyTest(unittest.TestCase):
    """Every L3 definition includes the zero-false-READY calibration gate."""

    def test_readiness_reference_is_the_scoring_source(self) -> None:
        readiness = read(READINESS_MD)
        self.assertRegex(
            readiness,
            r"L3:.*zero false READY",
            msg="readiness.md L3 line must include zero false READY",
        )

    def test_skill_and_template_mirror_the_gate(self) -> None:
        self.assertIn("zero false READY", read(SKILL_MD))
        self.assertRegex(read(READINESS_TEMPLATE), r"0 false READY|zero false READY")

    def test_design_final_l3_line_includes_the_gate(self) -> None:
        text = read(DESIGN_FINAL)
        l3_lines = [line for line in text.splitlines() if re.match(r"\s*-\s*L3[：:]", line)]
        self.assertTrue(l3_lines, msg="design-final.md has no L3 line")
        self.assertRegex(
            l3_lines[0],
            r"false READY\s*=\s*0|zero false READY|零 false READY",
        )


class RefreshQuestionDefaultTest(unittest.TestCase):
    """Five questions per run; refresh defaults to UNKNOWNS.md."""

    def test_question_protocol_states_the_refresh_default(self) -> None:
        protocol = read(QUESTION_PROTOCOL)
        self.assertRegex(
            protocol,
            r"(?s)refresh[^.]{0,200}defaults[^.]{0,120}UNKNOWNS\.md",
            msg="question-protocol.md must say refresh defaults to UNKNOWNS.md",
        )
        self.assertIn("blocking/high-impact", protocol)

    def test_every_active_mirror_carries_both_clauses(self) -> None:
        mirrors = {
            "AUTONOMY template": read(AUTONOMY_TEMPLATE),
            "AGENTS template": read(AGENTS_TEMPLATE),
            "SKILL.md": read(SKILL_MD),
            "README.md": read(REPO_ROOT / "README.md"),
            "sdd-ready/README.md": read(SKILL_DIR / "README.md"),
            "artifact-spec.md": read(ARTIFACT_SPEC),
            "workflow.md": read(SKILL_DIR / "references" / "workflow.md"),
        }
        for name, text in mirrors.items():
            lowered = text.lower()
            self.assertIn("refresh", lowered, msg=f"{name}: missing refresh clause")
            self.assertIn("unknowns.md", lowered, msg=f"{name}: missing UNKNOWNS.md default")
            self.assertIn("5", text, msg=f"{name}: missing question cap")

    def test_unqualified_bootstrap_refresh_cap_is_gone(self) -> None:
        assert_phrase_absent(
            r"bootstrap/refresh:\s*at most 5 high-impact questions\.",
            active_documents(),
        )


class SizeBudgetTest(unittest.TestCase):
    """Host hard cap and internal split trigger are separate budgets."""

    def test_skill_names_both_budgets_explicitly(self) -> None:
        skill = read(SKILL_MD)
        self.assertIn("Host load budget (hard)", skill)
        self.assertIn("500 lines", skill)
        self.assertIn("5k tokens", skill)
        self.assertIn("Split trigger (internal)", skill)
        self.assertIn("300 lines", skill)
        self.assertIn("2.5k tokens", skill)

    def test_budget_section_does_not_merge_the_two_limits(self) -> None:
        skill = read(SKILL_MD)
        match = re.search(r"(?ms)^## Size budgets\s*$(.*?)(?=^## |\Z)", skill)
        self.assertIsNotNone(match, msg="SKILL.md needs a '## Size budgets' section")
        assert match is not None
        section = match.group(1)
        self.assertRegex(section, r"Host load budget \(hard\)")
        self.assertRegex(section, r"Split trigger \(internal\)")
        self.assertRegex(section, r"stricter than the host cap")

    def test_design_final_distinguishes_the_limits(self) -> None:
        text = read(DESIGN_FINAL)
        self.assertRegex(text, r"500 行 / ≤5k tokens|500 lines / 5k tokens")
        self.assertRegex(text, r"300 行或 > 2\.5k tokens|300 lines or 2\.5k tokens")


class TemplatePlaceholderTest(unittest.TestCase):
    """Templates must not model menus the checker rejects."""

    def test_readiness_template_uses_a_single_level_placeholder(self) -> None:
        template = read(READINESS_TEMPLATE)
        self.assertNotRegex(template, r"Level:\s*<[^>\n]*\|")
        self.assertIn("Level: <level>", template)

    def test_feature_template_uses_a_single_verdict_placeholder(self) -> None:
        template = read(FEATURE_TEMPLATE)
        self.assertNotRegex(template, r"Verdict:\s*<[^>\n]*\|")
        self.assertIn("Verdict: <verdict>", template)

    def test_feature_report_scope_check_is_present(self) -> None:
        self.assertIn("Scope/non-goal check", read(FEATURE_TEMPLATE))
        self.assertIn("Scope/non-goal check", read(FEATURE_READINESS_MD))


class PortableTemplatesTest(unittest.TestCase):
    """Core templates stay language-neutral; Java conventions live in java.md."""

    JAVA_ONLY_GLOBS = (
        "src/main/java/",
        "src/main/resources/",
        "src/main/webapp/",
        "src/test/java/",
        "src/test/resources/",
    )
    JAVA_ONLY_BUILD_FILES = ("pom.xml", "build.gradle", "build.gradle.kts", "mvnw", "gradlew")
    CORE_REFERENCES = (
        "artifact-spec.md",
        "feature-readiness.md",
        "question-protocol.md",
        "readiness.md",
        "refresh.md",
    )

    def test_core_references_do_not_hardcode_java_layouts(self) -> None:
        for name in self.CORE_REFERENCES:
            text = read(SKILL_DIR / "references" / name)
            for glob in self.JAVA_ONLY_GLOBS:
                self.assertNotIn(glob, text, msg=f"references/{name} hardcodes {glob}")
            for prefix in ("src/main/", "src/test/"):
                self.assertNotIn(prefix, text, msg=f"references/{name} hardcodes {prefix}")
            for build_file in self.JAVA_ONLY_BUILD_FILES:
                self.assertNotIn(
                    build_file,
                    text,
                    msg=f"references/{name} hardcodes {build_file}; move it to java.md",
                )

    def test_core_templates_do_not_hardcode_java_layouts(self) -> None:
        for path in sorted(TEMPLATES_DIR.glob("*.md")):
            text = read(path)
            for glob in self.JAVA_ONLY_GLOBS:
                self.assertNotIn(glob, text, msg=f"{path.name} hardcodes {glob}")
            for build_file in self.JAVA_ONLY_BUILD_FILES:
                self.assertNotIn(build_file, text, msg=f"{path.name} hardcodes {build_file}")

    def test_core_templates_use_language_neutral_source_and_test_defaults(self) -> None:
        for name in ("DOMAIN.md", "FEATURE_READINESS.md", "QUALITY.md", "READINESS.md"):
            text = read(TEMPLATES_DIR / name)
            self.assertIn("src/**", text, msg=f"{name} needs a language-neutral source glob")
            self.assertIn("tests/**", text, msg=f"{name} needs a language-neutral test glob")

    def test_java_adapter_owns_java_specific_globs(self) -> None:
        text = read(SKILL_DIR / "references" / "java.md")
        for glob in self.JAVA_ONLY_GLOBS:
            self.assertIn(glob, text, msg=f"java.md must document {glob}")
        for build_file in ("pom.xml", "build.gradle", "build.gradle.kts", "mvnw", "gradlew"):
            self.assertIn(build_file, text, msg=f"java.md must document {build_file}")

    def test_artifact_spec_keeps_both_domain_layouts_canonical(self) -> None:
        spec = read(ARTIFACT_SPEC)
        self.assertIn("docs/DOMAIN.md", spec)
        self.assertIn("docs/domain/<context>.md", spec)


class ForbiddenPhraseTest(unittest.TestCase):
    """Reviewed exact phrases that must not return to the active docs."""

    FORBIDDEN = (
        r"≤\s*100\s*open",
        r"\b100\s+open\b",
        r"Naming one only to say it is optional",
        r"bootstrap/refresh:\s*at most 5 high-impact questions\.",
    )

    def test_forbidden_phrases_are_absent(self) -> None:
        documents = active_documents()
        for pattern in self.FORBIDDEN:
            assert_phrase_absent(pattern, documents)

    def test_autonomy_template_is_not_preconfirmed(self) -> None:
        self.assertNotIn("confidence: decided", read(AUTONOMY_TEMPLATE))


if __name__ == "__main__":
    unittest.main()
