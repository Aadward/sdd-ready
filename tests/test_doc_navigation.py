"""Navigability and de-duplication contract for the active skill docs.

The installable skill must stay cheap to load and easy to navigate:

* every reference longer than 100 lines starts with a ``## Contents`` table;
* the table covers every real H2 heading and every link resolves;
* headings inside fenced examples are data, not navigation targets;
* every reference has exactly one "Read when" pointer in ``SKILL.md``;
* the main skill stays inside the 300-line / 2.5k-token split trigger;
* detailed rule bodies live in references, not in the main skill.

The scope is the explicit :data:`REFERENCE_ALLOWLIST`. Historical documents
(``docs/design*.md``, changelogs, pilot/calibration reports) and
``tests/fixtures/**`` are intentionally excluded: they preserve old examples.

Token counts use ``ceil(characters / 4)`` as a documented, stdlib-only
approximation. It is conservative for English Markdown and is the same estimate
used by the maintainer notes; no tokenizer is required to run the suite.
"""
from __future__ import annotations

import math
import re
import sys
import unittest
from pathlib import Path
from typing import Dict, Iterable, List, Sequence, Set, Tuple

REPO_ROOT = Path(__file__).resolve().parents[1]
SKILL_DIR = REPO_ROOT / "sdd-ready"
SKILL_MD = SKILL_DIR / "SKILL.md"
REFERENCES_DIR = SKILL_DIR / "references"

if str(SKILL_DIR / "scripts") not in sys.path:
    sys.path.insert(0, str(SKILL_DIR / "scripts"))

from sdd_ready_lib.markdown import slugify_heading  # noqa: E402  (path set above)

# Explicit allowlist: a new reference must be added here and given a pointer.
REFERENCE_ALLOWLIST: Tuple[str, ...] = (
    "artifact-spec.md",
    "feature-readiness.md",
    "java.md",
    "openspec-adapter.md",
    "question-protocol.md",
    "readiness.md",
    "refresh.md",
    "workflow.md",
)

TOC_MINIMUM_LINES = 100
SKILL_MAX_LINES = 300
SKILL_MAX_TOKENS = 2500
SKILL_TARGET_TOKENS = 2200
CHARS_PER_TOKEN = 4

HEADING_PATTERN = re.compile(r"^(#{1,6})\s+(.+?)\s*$")
MARKDOWN_LINK_PATTERN = re.compile(r"\[[^\]]+\]\(([^)]+)\)")
TOC_LINK_PATTERN = re.compile(r"\[[^\]]+\]\(#([^)]+)\)")
MODE_TAG_PATTERN = re.compile(r"`(?:A\+B|A only|A|B)`")


def read(path: Path) -> str:
    return path.read_text(encoding="utf-8")


def unfenced_headings(text: str) -> List[Tuple[int, str]]:
    """Return ``(level, title)`` for headings outside fenced code blocks."""
    headings: List[Tuple[int, str]] = []
    in_fence = False
    for line in text.splitlines():
        stripped = line.lstrip()
        if stripped.startswith("```") or stripped.startswith("~~~"):
            in_fence = not in_fence
            continue
        if in_fence:
            continue
        match = HEADING_PATTERN.match(line)
        if match:
            headings.append((len(match.group(1)), match.group(2)))
    return headings


def split_h2(text: str) -> List[Tuple[str, str]]:
    """Split at real H2 headings, ignoring fenced examples."""
    preamble: List[str] = []
    sections: List[Tuple[str, str]] = []
    title: str | None = None
    body: List[str] = []
    in_fence = False

    def flush() -> None:
        nonlocal title, body
        if title is not None:
            sections.append((title, "\n".join(body)))
        title = None
        body = []

    for line in text.splitlines():
        stripped = line.lstrip()
        if stripped.startswith("```") or stripped.startswith("~~~"):
            in_fence = not in_fence
            (body if title is not None else preamble).append(line)
            continue
        if not in_fence:
            match = HEADING_PATTERN.match(line)
            if match:
                level = len(match.group(1))
                if level == 2:
                    flush()
                    title = match.group(2)
                    continue
                if level == 1 and title is not None:
                    flush()
                    preamble.append(line)
                    continue
        (body if title is not None else preamble).append(line)
    flush()
    return sections


def toc_errors(text: str, *, name: str = "doc", minimum_lines: int = TOC_MINIMUM_LINES) -> List[str]:
    """Return navigation failures for one Markdown document."""
    line_count = len(text.splitlines())
    if line_count <= minimum_lines:
        return []

    sections = split_h2(text)
    if not sections or sections[0][0].strip().lower() != "contents":
        return [f"{name}: {line_count} lines but no leading '## Contents' section"]

    errors: List[str] = []
    contents_body = sections[0][1]
    targets = TOC_LINK_PATTERN.findall(contents_body)
    target_set = set(targets)
    if not targets:
        errors.append(f"{name}: '## Contents' has no local '#anchor' links")
    if len(targets) != len(target_set):
        errors.append(f"{name}: '## Contents' repeats a link target")

    all_slugs = {slugify_heading(title) for _, title in unfenced_headings(text)}
    for target in sorted(target_set):
        if target not in all_slugs:
            errors.append(f"{name}: TOC link #{target} matches no heading")

    for title, _ in sections[1:]:
        slug = slugify_heading(title)
        if slug not in target_set:
            errors.append(f"{name}: TOC is missing H2 '{title}' (#{slug})")
    return errors


def read_when_errors(
    skill_text: str,
    reference_names: Sequence[str] = REFERENCE_ALLOWLIST,
) -> List[str]:
    """Return failures for the ``## References`` read-when pointer table."""
    sections = split_h2(skill_text)
    reference_body = next(
        (body for title, body in sections if title.strip().lower() == "references"),
        None,
    )
    if reference_body is None:
        return ["SKILL.md: missing '## References' section"]

    errors: List[str] = []
    bullets = [line for line in reference_body.splitlines() if line.startswith("- ")]
    linked_targets = {
        target
        for line in bullets
        for target in MARKDOWN_LINK_PATTERN.findall(line)
        if target.startswith("references/")
    }
    for name in reference_names:
        pattern = re.compile(r"\(references/" + re.escape(name) + r"(?:#[^)]*)?\)")
        matches = [line for line in bullets if pattern.search(line)]
        if len(matches) != 1:
            errors.append(f"SKILL.md: expected one read-when bullet for {name}, found {len(matches)}")
            continue
        bullet = matches[0]
        if "Read when:" not in bullet:
            errors.append(f"SKILL.md: pointer for {name} does not say 'Read when:'")
        if not MODE_TAG_PATTERN.search(bullet):
            errors.append(f"SKILL.md: pointer for {name} has no `A`/`B` mode tag")

    for target in sorted(linked_targets):
        relative = target.split("#", 1)[0]
        name = relative.rsplit("/", 1)[-1]
        if name not in reference_names:
            errors.append(f"SKILL.md: read-when list links an unlisted reference {target}")
    return errors


def skill_measurements(text: str) -> Dict[str, int]:
    """Return the documented line/word/character/token measurements."""
    return {
        "lines": len(text.splitlines()),
        "words": len(text.split()),
        "characters": len(text),
        "tokens": math.ceil(len(text) / CHARS_PER_TOKEN),
    }


class ReferenceTocTest(unittest.TestCase):
    """Long references expose a complete, resolving table of contents."""

    def test_reference_allowlist_matches_the_installable_references(self) -> None:
        actual = {path.name for path in REFERENCES_DIR.glob("*.md")}
        self.assertEqual(
            actual,
            set(REFERENCE_ALLOWLIST),
            msg="add new references to REFERENCE_ALLOWLIST and give them a read-when pointer",
        )

    def test_every_long_reference_has_a_complete_toc(self) -> None:
        failures: List[str] = []
        for name in REFERENCE_ALLOWLIST:
            path = REFERENCES_DIR / name
            failures.extend(toc_errors(read(path), name=name))
        self.assertEqual(failures, [], msg="\n".join(failures))

    def test_toc_lint_can_fail_on_a_missing_toc(self) -> None:
        text = "# Long doc\n\n" + "\n\n".join(f"line {index}" for index in range(120)) + "\n\n## Real\n"
        self.assertTrue(toc_errors(text, name="synthetic"))

    def test_toc_lint_ignores_fenced_headings(self) -> None:
        text = (
            "# Doc\n\n```md\n## Scores\n```\n\n## Contents\n\n- [Real](#real)\n\n## Real\n\ntext\n"
        )
        self.assertEqual(toc_errors(text, name="synthetic", minimum_lines=0), [])


class ReadWhenPointerTest(unittest.TestCase):
    """Every reference is reachable from one explicit read-when bullet."""

    def test_every_reference_has_one_tagged_read_when_pointer(self) -> None:
        failures = read_when_errors(read(SKILL_MD))
        self.assertEqual(failures, [], msg="\n".join(failures))

    def test_read_when_lint_can_fail_on_a_missing_condition(self) -> None:
        synthetic = (
            "# Skill\n\n## References\n\n"
            "- [references/workflow.md](references/workflow.md) — phases. `A+B`\n"
        )
        self.assertTrue(read_when_errors(synthetic, ["workflow.md"]))


class SkillBudgetTest(unittest.TestCase):
    """The main skill stays inside the split trigger and the dedup target."""

    def setUp(self) -> None:
        self.measurements = skill_measurements(read(SKILL_MD))

    def test_skill_is_inside_the_split_trigger(self) -> None:
        self.assertLessEqual(
            self.measurements["lines"],
            SKILL_MAX_LINES,
            msg=f"SKILL.md is {self.measurements}",
        )
        self.assertLessEqual(
            self.measurements["tokens"],
            SKILL_MAX_TOKENS,
            msg=f"SKILL.md is {self.measurements} (chars/4 approximation)",
        )

    def test_skill_hits_the_dedup_token_target(self) -> None:
        self.assertLessEqual(
            self.measurements["tokens"],
            SKILL_TARGET_TOKENS,
            msg=f"SKILL.md is {self.measurements} (chars/4 approximation)",
        )


class SkillDedupTest(unittest.TestCase):
    """Rule bodies have one authoritative home: the references."""

    # Reviewed phrases copied from reference bodies that must not return.
    DETAIL_PHRASES = (
        "| Requirement clarity |",
        "field-level payload comparison",
        "Activation/wiring and fail-closed coverage",
        "Question template",
        "Default if unanswered",
        "Calibration protocol",
        "Initial snapshot vs incremental update framing",
        "Harvest evidence** — product docs, schemas/migrations",
        "each says what was searched, why evidence is insufficient, options, recommendation, default, impact, reversibility",
        "Require activation/fail-closed coverage",
        "Read [references/workflow.md](references/workflow.md) and",
    )

    def test_skill_does_not_restate_reference_detail(self) -> None:
        skill = read(SKILL_MD)
        found = [phrase for phrase in self.DETAIL_PHRASES if phrase in skill]
        self.assertEqual(found, [], msg=f"SKILL.md restates reference detail: {found}")

    def test_skill_keeps_the_safety_non_negotiables(self) -> None:
        skill = read(SKILL_MD)
        for phrase in (
            "No SDD artifacts",
            "No implementation / PR / review packet",
            "zero false READY",
            "confirmed `AUTONOMY`",
            "B never names, requires, or recommends",
            "blocking",
        ):
            self.assertIn(phrase, skill, msg=f"SKILL.md dropped the safety one-liner {phrase!r}")


if __name__ == "__main__":
    unittest.main()
