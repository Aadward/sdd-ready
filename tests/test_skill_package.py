"""Host-loadability and packaging invariants for the ``sdd-ready`` skill.

The tests in this module treat ``sdd-ready/`` as the installable package. They
copy it to a temporary directory and check the same things a strict Agent
Skills host needs: a ``SKILL.md`` with valid, spec-allowed frontmatter, the
supporting files the instructions reference, no downstream PR material, and
install documentation for each supported host.

The authoritative ``skills-ref``/``agentskills`` validator and PyYAML are
optional at the test level so the standard-library fixture harness can still
run on a bare Python install. CI installs both and runs them here.
"""
from __future__ import annotations

import re
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from typing import List, Optional, Sequence, Tuple

try:  # PyYAML is optional locally; CI installs it.
    import yaml
except ImportError:  # pragma: no cover - exercised on bare installs
    yaml = None

REPO_ROOT = Path(__file__).resolve().parents[1]
SKILL_DIR = REPO_ROOT / "sdd-ready"
SKILL_MD = SKILL_DIR / "SKILL.md"

ALLOWED_FRONTMATTER_FIELDS = {
    "name",
    "description",
    "license",
    "allowed-tools",
    "metadata",
    "compatibility",
}

REQUIRED_SKILL_FILES = (
    "SKILL.md",
    "README.md",
    "references/workflow.md",
    "references/artifact-spec.md",
    "references/feature-readiness.md",
    "assets/templates/READINESS.md",
    "assets/templates/FEATURE_READINESS.md",
    "scripts/sdd_ready.py",
    "scripts/sdd_ready_lib/__init__.py",
)

# Paths that must never ship inside the installed readiness-gate skill.
FORBIDDEN_PATH_PARTS = (
    "downstream",
    "pr-packet",
    "review-packet",
    "context-pack",
)


def read_skill_text() -> str:
    return SKILL_MD.read_text(encoding="utf-8")


def split_frontmatter(text: str) -> Tuple[List[str], str]:
    """Return the frontmatter lines and the Markdown body."""
    lines = text.splitlines()
    if not lines or lines[0].strip() != "---":
        raise AssertionError("SKILL.md must start with a '---' frontmatter fence")
    try:
        end = lines.index("---", 1)
    except ValueError as exc:
        raise AssertionError("SKILL.md frontmatter must be closed with '---'") from exc
    return lines[1:end], "\n".join(lines[end + 1 :])


def top_level_keys(frontmatter_lines: Sequence[str]) -> List[str]:
    keys: List[str] = []
    for line in frontmatter_lines:
        if not line.strip() or line[0] in " \t#":
            continue
        match = re.match(r"([A-Za-z0-9_-]+):", line)
        if match:
            keys.append(match.group(1))
    return keys


def scalar_value(frontmatter_lines: Sequence[str], key: str) -> Optional[str]:
    """Read a simple or quoted single-line scalar without a YAML dependency."""
    prefix = key + ":"
    for line in frontmatter_lines:
        if line.startswith(prefix):
            value = line[len(prefix) :].strip()
            if len(value) >= 2 and value[0] == value[-1] and value[0] in ("'", '"'):
                return value[1:-1]
            return value
    return None


def folded_scalar(frontmatter_lines: Sequence[str], key: str) -> Optional[str]:
    """Read a plain/quoted scalar or a ``>``/``>-`` folded block scalar."""
    lines = list(frontmatter_lines)
    for index, line in enumerate(lines):
        if not line.startswith(key + ":"):
            continue
        value = line[len(key) + 1 :].strip()
        if value in (">", ">-", "|", "|-"):
            collected: List[str] = []
            for following in lines[index + 1 :]:
                if following and following[0] not in " \t":
                    break
                collected.append(following.strip())
            joiner = "\n" if value in ("|", "|-") else " "
            return joiner.join(part for part in collected if part).strip()
        if len(value) >= 2 and value[0] == value[-1] and value[0] in ("'", '"'):
            return value[1:-1]
        return value
    return None


def metadata_version(frontmatter_lines: Sequence[str]) -> Optional[str]:
    in_metadata = False
    for line in frontmatter_lines:
        if line.startswith("metadata:"):
            in_metadata = True
            continue
        if in_metadata:
            if line and line[0] not in " \t":
                break
            match = re.match(r"\s+version:\s*(.+)$", line)
            if match:
                value = match.group(1).strip()
                if len(value) >= 2 and value[0] == value[-1] and value[0] in ("'", '"'):
                    return value[1:-1]
                return value
    return None


def iter_package_paths(root: Path):
    for path in root.rglob("*"):
        if path.is_file():
            yield path.relative_to(root).as_posix()


def markdown_link_targets(text: str) -> List[str]:
    return re.findall(r"\[[^\]]+\]\(([^)]+)\)", text)


class FrontmatterTest(unittest.TestCase):
    maxDiff = None

    def setUp(self) -> None:
        self.lines, self.body = split_frontmatter(read_skill_text())

    def test_frontmatter_uses_only_spec_allowed_fields(self) -> None:
        keys = top_level_keys(self.lines)
        self.assertEqual(
            len(keys),
            len(set(keys)),
            msg=f"duplicate frontmatter fields: {keys}",
        )
        self.assertEqual(
            set(keys),
            ALLOWED_FRONTMATTER_FIELDS & set(keys),
            msg=f"unexpected frontmatter fields: {sorted(set(keys) - ALLOWED_FRONTMATTER_FIELDS)}",
        )
        self.assertEqual(
            {"name", "description", "license", "metadata"} & set(keys),
            {"name", "description", "license", "metadata"},
        )

    def test_name_matches_skill_directory(self) -> None:
        self.assertEqual(scalar_value(self.lines, "name"), "sdd-ready")
        self.assertEqual(SKILL_DIR.name, "sdd-ready")

    def test_license_is_declared(self) -> None:
        self.assertEqual(scalar_value(self.lines, "license"), "UNLICENSED")

    def test_metadata_version_is_the_quoted_string_030(self) -> None:
        version_line = next(
            (line for line in self.lines if re.match(r"\s+version:", line)),
            None,
        )
        self.assertIsNotNone(version_line, msg="metadata.version is missing")
        assert version_line is not None
        raw = version_line.split(":", 1)[1].strip()
        self.assertTrue(
            raw.startswith('"') and raw.endswith('"'),
            msg=f"metadata.version must be a quoted YAML string, got {raw!r}",
        )
        self.assertEqual(metadata_version(self.lines), "0.3.0")

    def test_description_contract(self) -> None:
        description = folded_scalar(self.lines, "description")
        self.assertIsNotNone(description)
        assert description is not None
        self.assertLessEqual(len(description), 1024)
        self.assertNotIn("<", description)
        self.assertNotIn(">", description)
        self.assertTrue(
            description.startswith("Use sdd-ready"),
            msg=f"description should be imperative and front-load the skill name: {description[:80]!r}",
        )

        opening = description[:300].lower()
        for trigger in ("readiness", "bootstrap", "refresh", "assess"):
            self.assertIn(
                trigger,
                opening,
                msg=f"{trigger!r} must be front-loaded in the first 300 characters",
            )

        lowered = description.lower()
        for boundary in ("do not use", "spec", "implementation", "pr"):
            self.assertIn(
                boundary,
                lowered,
                msg=f"description must state the negative boundary {boundary!r}",
            )

    def test_compatibility_stays_within_spec_limit(self) -> None:
        compatibility = folded_scalar(self.lines, "compatibility")
        self.assertIsNotNone(compatibility)
        assert compatibility is not None
        self.assertLessEqual(len(compatibility), 500)

    def test_body_has_no_install_only_package_material(self) -> None:
        self.assertNotIn("downstream/", self.body)


class YamlFrontmatterTest(unittest.TestCase):
    """Semantic YAML checks, skipped when PyYAML is unavailable."""

    @unittest.skipIf(yaml is None, "PyYAML not installed; run package checks in CI or install PyYAML")
    def test_frontmatter_parses_as_yaml(self) -> None:
        lines, _ = split_frontmatter(read_skill_text())
        metadata = yaml.safe_load("\n".join(lines))
        self.assertIsInstance(metadata, dict)
        assert isinstance(metadata, dict)
        self.assertEqual(set(metadata) - ALLOWED_FRONTMATTER_FIELDS, set())
        self.assertEqual(metadata["name"], "sdd-ready")
        self.assertIsInstance(metadata["description"], str)
        self.assertEqual(metadata["license"], "UNLICENSED")
        self.assertIsInstance(metadata["metadata"], dict)
        self.assertEqual(metadata["metadata"].get("version"), "0.3.0")
        self.assertIsInstance(metadata["metadata"].get("version"), str)


class InstalledCopyTest(unittest.TestCase):
    def test_installed_copy_keeps_required_files_and_frontmatter_shape(self) -> None:
        with tempfile.TemporaryDirectory(prefix="sdd-ready-install-") as location:
            installed = Path(location) / "sdd-ready"
            shutil.copytree(str(SKILL_DIR), str(installed))

            for relative in REQUIRED_SKILL_FILES:
                self.assertTrue(
                    (installed / relative).is_file(),
                    msg=f"installed copy is missing {relative}",
                )

            copied_text = (installed / "SKILL.md").read_text(encoding="utf-8")
            copied_lines, _ = split_frontmatter(copied_text)
            self.assertEqual(scalar_value(copied_lines, "name"), installed.name)
            self.assertEqual(metadata_version(copied_lines), "0.3.0")

            for relative in iter_package_paths(installed):
                lowered = relative.lower()
                for forbidden in FORBIDDEN_PATH_PARTS:
                    self.assertNotIn(
                        forbidden,
                        lowered,
                        msg=f"installed skill must not contain {relative!r}",
                    )

    def test_package_has_no_downstream_pr_artifacts(self) -> None:
        for relative in iter_package_paths(SKILL_DIR):
            lowered = relative.lower()
            for forbidden in FORBIDDEN_PATH_PARTS:
                self.assertNotIn(
                    forbidden,
                    lowered,
                    msg=f"move {relative!r} out of the installable skill directory",
                )

    def test_copied_helper_runs_with_its_sibling_package(self) -> None:
        with tempfile.TemporaryDirectory(prefix="sdd-ready-helper-") as location:
            installed = Path(location) / "sdd-ready"
            shutil.copytree(str(SKILL_DIR), str(installed))
            result = subprocess.run(
                [sys.executable, str(installed / "scripts" / "sdd_ready.py"), "--help"],
                cwd=str(installed),
                capture_output=True,
                text=True,
                encoding="utf-8",
                errors="replace",
                timeout=60,
            )
            output = f"stdout:\n{result.stdout}\nstderr:\n{result.stderr}"
            self.assertEqual(result.returncode, 0, msg=f"copied helper failed\n{output}")
            self.assertIn("usage", result.stdout.lower(), msg=f"copied helper has no help text\n{output}")


class PackageLinksTest(unittest.TestCase):
    def test_relative_markdown_links_stay_inside_the_installed_package(self) -> None:
        package_root = SKILL_DIR.resolve()
        documents = sorted(SKILL_DIR.rglob("*.md"))
        self.assertTrue(documents, msg="no Markdown documents found in the package")
        for document in documents:
            name = document.relative_to(SKILL_DIR).as_posix()
            for target in markdown_link_targets(document.read_text(encoding="utf-8")):
                if target.startswith(("http://", "https://", "mailto:", "#")):
                    continue
                if "{" in target or "<" in target:
                    continue
                path_part = target.split("#", 1)[0]
                if not path_part:
                    continue
                resolved = (document.parent / path_part).resolve()
                self.assertTrue(
                    resolved.is_relative_to(package_root),
                    msg=f"{name} links outside the installed package: {target}",
                )
                self.assertTrue(
                    resolved.exists(),
                    msg=f"{name} has a broken relative link: {target}",
                )


class InstallDocumentationTest(unittest.TestCase):
    def test_skill_readme_documents_all_host_paths_and_license(self) -> None:
        readme = (SKILL_DIR / "README.md").read_text(encoding="utf-8")
        for expected in (
            ".opencode/skills/sdd-ready/",
            ".claude/skills/sdd-ready/",
            ".agents/skills/sdd-ready/",
            "UNLICENSED",
        ):
            self.assertIn(expected, readme)
        self.assertIn("docs/downstream", readme)
        self.assertNotIn("kept in `downstream/`", readme)

    def test_repo_readme_documents_codex_install_path(self) -> None:
        readme = (REPO_ROOT / "README.md").read_text(encoding="utf-8")
        self.assertIn(".agents/skills/sdd-ready/", readme)


class SkillsRefValidationTest(unittest.TestCase):
    def test_reference_validator_accepts_the_skill(self) -> None:
        executable = shutil.which("skills-ref") or shutil.which("agentskills")
        if executable is None:
            self.skipTest(
                "skills-ref/agentskills is not installed; run "
                "`pip install skills-ref` (Python >= 3.11) or rely on the "
                "skill-package CI workflow"
            )
        result = subprocess.run(
            [executable, "validate", str(SKILL_DIR)],
            cwd=str(REPO_ROOT),
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="replace",
            timeout=60,
        )
        output = f"stdout:\n{result.stdout}\nstderr:\n{result.stderr}"
        self.assertEqual(result.returncode, 0, msg=f"skills-ref failed\n{output}")


if __name__ == "__main__":
    unittest.main()
