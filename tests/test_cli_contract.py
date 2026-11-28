"""Subprocess-level contract tests for the sdd-ready helper CLI.

These tests invoke the helper exactly as a user or CI job would. They pin the
parts of the public contract that the fixture harness intentionally leaves
open: help/version behavior, usage and root errors, exact JSON key sets,
selected human output and ordering, manifest state transitions, the
``manifest --dry-run`` flag, and the import/copy packaging seam.
"""
from __future__ import annotations

import json
import os
import shutil
import subprocess
import sys
import tempfile
import unittest
from contextlib import contextmanager
from pathlib import Path
from typing import Dict, Iterator, Optional, Sequence

REPO_ROOT = Path(__file__).resolve().parents[1]
HELPER = REPO_ROOT / "sdd-ready" / "scripts" / "sdd_ready.py"
SCRIPTS_DIR = HELPER.parent
FIXTURES_ROOT = Path(__file__).resolve().parent / "fixtures"
MANIFEST_REL = Path("docs") / "sdd" / "manifest.json"
TIMEOUT_SECONDS = 60

INVENTORY_KEYS = {
    "root",
    "files_scanned",
    "languages",
    "manifests",
    "commands",
    "java",
    "test_dirs",
    "ci",
    "top_level_dirs",
    "entry_candidates",
    "docs",
    "openspec",
    "git_head",
}
CHECK_KEYS = {"root", "errors", "warnings"}
MANIFEST_KEYS = {"manifest", "comparison", "written"}
MANIFEST_DOCUMENT_KEYS = {"version", "root", "generated_at", "git_head", "docs"}
COMPARISON_KEYS = {"status", "path", "docs"}
DOC_ENTRY_KEYS = {"kind", "scope", "verified", "sources", "files", "hashes"}

STALE_WARNINGS = [
    "docs/ARCHITECTURE.md: evidence changed since last manifest; refresh needed",
    "docs/DOMAIN.md: evidence changed since last manifest; refresh needed",
    "docs/GLOSSARY.md: evidence changed since last manifest; refresh needed",
    "docs/INDEX.md: evidence changed since last manifest; refresh needed",
    "docs/PROJECT.md: evidence changed since last manifest; refresh needed",
    "docs/QUALITY.md: evidence changed since last manifest; refresh needed",
    "docs/sdd/READINESS.md: evidence changed since last manifest; refresh needed",
    "docs/sdd/UNKNOWNS.md: evidence changed since last manifest; refresh needed",
]
FEATURE_ERRORS = [
    "docs/sdd/features/blocked-export/READINESS.md: missing/invalid `- Verdict: <READY|READY_WITH_ASSUMPTIONS|NOT_READY>` (unfilled menus are invalid)",
    "docs/sdd/features/blocked-export/READINESS.md: missing `## Scores` section",
    "docs/sdd/features/blocked-export/READINESS.md: missing `## Assumptions` section",
    "docs/sdd/features/blocked-export/READINESS.md: missing `## Gaps` section",
]


def run_helper(
    argv: Sequence[object],
    cwd: Optional[Path] = None,
    helper: Path = HELPER,
    python_args: Sequence[str] = (),
) -> subprocess.CompletedProcess:
    """Run the helper with the same encoding guarantees as the fixture harness."""
    env = os.environ.copy()
    env["PYTHONIOENCODING"] = "utf-8"
    env["PYTHONDONTWRITEBYTECODE"] = "1"
    env["PYTHONNOUSERSITE"] = "1"
    command = [sys.executable]
    command.extend(python_args)
    command.append(str(helper))
    command.extend(str(arg) for arg in argv)
    return subprocess.run(
        command,
        cwd=str(cwd or REPO_ROOT),
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace",
        timeout=TIMEOUT_SECONDS,
        env=env,
    )


def parse_json(test: unittest.TestCase, result: subprocess.CompletedProcess) -> Dict[str, object]:
    try:
        document = json.loads(result.stdout)
    except json.JSONDecodeError as exc:
        test.fail(f"stdout is not one JSON document ({exc})\nstdout:\n{result.stdout}\nstderr:\n{result.stderr}")
    test.assertIsInstance(document, dict)
    return document


def fixture(name: str) -> Path:
    return FIXTURES_ROOT / name


@contextmanager
def copied_fixture(name: str) -> Iterator[Path]:
    """Yield a temporary copy so a test can mutate repository state."""
    with tempfile.TemporaryDirectory(prefix=f"sdd-ready-contract-{name}-") as location:
        destination = Path(location) / name
        shutil.copytree(str(fixture(name)), str(destination))
        yield destination


def read_manifest(root: Path) -> Dict[str, object]:
    document = json.loads((root / MANIFEST_REL).read_text(encoding="utf-8"))
    assert isinstance(document, dict)
    return document


class HelpVersionAndUsageTest(unittest.TestCase):
    def test_global_help_is_stdout_and_lists_commands(self) -> None:
        result = run_helper(["--help"])
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(result.stderr, "")
        self.assertIn("usage:", result.stdout)
        for token in ("inventory", "check", "manifest", "--version"):
            self.assertIn(token, result.stdout)

    def test_subcommand_help_lists_flags(self) -> None:
        expectations = {
            "inventory": ("--root", "--max-files", "--json"),
            "check": ("--root", "--json", "--strict", "--allow-missing"),
            "manifest": ("--root", "--write", "--dry-run", "--json"),
        }
        for command, flags in expectations.items():
            with self.subTest(command=command):
                result = run_helper([command, "--help"])
                self.assertEqual(result.returncode, 0, result.stderr)
                self.assertEqual(result.stderr, "")
                self.assertIn("usage:", result.stdout)
                for flag in flags:
                    self.assertIn(flag, result.stdout)
        manifest_help = run_helper(["manifest", "--help"]).stdout
        self.assertIn("report without writing", manifest_help)

    def test_version_prints_current_skill_version(self) -> None:
        result = run_helper(["--version"])
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(result.stdout, "0.3.0\n")
        self.assertEqual(result.stderr, "")

    def test_version_works_without_site_packages(self) -> None:
        result = run_helper(["--version"], python_args=("-S",))
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(result.stdout, "0.3.0\n")

    def test_no_command_is_a_usage_error(self) -> None:
        result = run_helper([])
        self.assertEqual(result.returncode, 2)
        self.assertEqual(result.stdout, "")
        self.assertIn("usage:", result.stderr)
        self.assertIn("required", result.stderr)

    def test_unknown_command_is_a_usage_error(self) -> None:
        result = run_helper(["frobnicate"])
        self.assertEqual(result.returncode, 2)
        self.assertEqual(result.stdout, "")
        self.assertIn("invalid choice", result.stderr)

    def test_unknown_flag_is_a_usage_error(self) -> None:
        result = run_helper(["check", "--bogus"])
        self.assertEqual(result.returncode, 2)
        self.assertEqual(result.stdout, "")
        self.assertIn("unrecognized arguments: --bogus", result.stderr)

    def test_flags_remain_subcommand_scoped(self) -> None:
        result = run_helper(["--json", "inventory"])
        self.assertEqual(result.returncode, 2)
        self.assertEqual(result.stdout, "")
        self.assertIn("unrecognized arguments", result.stderr)


class RootErrorsTest(unittest.TestCase):
    def test_each_command_rejects_a_file_root_on_stderr(self) -> None:
        with tempfile.TemporaryDirectory(prefix="sdd-ready-file-root-") as location:
            target = Path(location) / "not-a-directory.txt"
            target.write_text("x", encoding="utf-8")
            for command in ("inventory", "check", "manifest"):
                with self.subTest(command=command):
                    result = run_helper([command, "--root", str(target)])
                    self.assertEqual(result.returncode, 2)
                    self.assertEqual(result.stdout, "")
                    self.assertIn(f"Not a directory: {target.resolve()}", result.stderr)

    def test_each_command_rejects_a_missing_root_on_stderr(self) -> None:
        with tempfile.TemporaryDirectory(prefix="sdd-ready-missing-") as location:
            target = Path(location) / "does-not-exist"
            for command in ("inventory", "check", "manifest"):
                with self.subTest(command=command):
                    result = run_helper([command, "--root", str(target)])
                    self.assertEqual(result.returncode, 2)
                    self.assertEqual(result.stdout, "")
                    self.assertIn(f"Not a directory: {target.resolve()}", result.stderr)

    def test_manifest_write_does_not_write_when_root_is_invalid(self) -> None:
        with tempfile.TemporaryDirectory(prefix="sdd-ready-file-root-") as location:
            target = Path(location) / "not-a-directory.txt"
            target.write_text("x", encoding="utf-8")
            result = run_helper(["manifest", "--root", str(target), "--write"])
            self.assertEqual(result.returncode, 2)
            self.assertEqual(result.stdout, "")
            self.assertIn("Not a directory:", result.stderr)
            self.assertFalse((Path(location) / MANIFEST_REL).exists())


class JsonShapeTest(unittest.TestCase):
    def test_inventory_json_has_exact_top_level_shape(self) -> None:
        result = run_helper(["inventory", "--root", str(fixture("clean")), "--json"])
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(result.stderr, "")
        document = parse_json(self, result)
        self.assertEqual(set(document), INVENTORY_KEYS)
        self.assertEqual(document["root"], str(fixture("clean").resolve()))
        self.assertIs(type(document["files_scanned"]), int)
        self.assertIsInstance(document["languages"], list)
        for item in document["languages"]:
            self.assertIsInstance(item, list)
            self.assertEqual(len(item), 2)
            self.assertIsInstance(item[0], str)
            self.assertIs(type(item[1]), int)
        self.assertIsInstance(document["manifests"], list)
        self.assertIsInstance(document["commands"], dict)
        self.assertIsNone(document["java"])
        self.assertIsInstance(document["test_dirs"], list)
        self.assertIsInstance(document["ci"], list)
        self.assertIsInstance(document["top_level_dirs"], list)
        for item in document["top_level_dirs"]:
            self.assertIsInstance(item, list)
            self.assertEqual(len(item), 2)
            self.assertIs(type(item[1]), int)
        self.assertIsInstance(document["entry_candidates"], list)
        self.assertIn("src/app.py", document["entry_candidates"])
        self.assertIsInstance(document["docs"], list)
        self.assertIn("docs/PROJECT.md", document["docs"])
        self.assertIsNone(document["openspec"])
        self.assertTrue(document["git_head"] is None or isinstance(document["git_head"], str))

    def test_check_json_has_exact_top_level_shape(self) -> None:
        result = run_helper(["check", "--root", str(fixture("clean")), "--json"])
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(result.stderr, "")
        document = parse_json(self, result)
        self.assertEqual(set(document), CHECK_KEYS)
        self.assertEqual(document["root"], str(fixture("clean").resolve()))
        self.assertEqual(document["errors"], [])
        self.assertEqual(document["warnings"], [])
        self.assertIsInstance(document["errors"], list)
        self.assertIsInstance(document["warnings"], list)

    def test_manifest_json_has_exact_nested_shape(self) -> None:
        result = run_helper(["manifest", "--root", str(fixture("clean")), "--json"])
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(result.stderr, "")
        document = parse_json(self, result)
        self.assertEqual(set(document), MANIFEST_KEYS)

        manifest = document["manifest"]
        self.assertIsInstance(manifest, dict)
        self.assertEqual(set(manifest), MANIFEST_DOCUMENT_KEYS)
        self.assertEqual(manifest["version"], 1)
        self.assertEqual(manifest["root"], ".")
        self.assertRegex(
            manifest["generated_at"],
            r"^\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}\+00:00$",
        )
        self.assertIsInstance(manifest["docs"], dict)
        self.assertTrue(manifest["docs"])
        for relative, entry in manifest["docs"].items():
            self.assertIsInstance(relative, str)
            self.assertIsInstance(entry, dict)
            self.assertEqual(set(entry), DOC_ENTRY_KEYS)
            self.assertIsInstance(entry["sources"], list)
            self.assertIsInstance(entry["files"], list)
            self.assertIsInstance(entry["hashes"], dict)
            for source in entry["files"]:
                self.assertIsInstance(source, str)
            for key, digest in entry["hashes"].items():
                self.assertIsInstance(key, str)
                self.assertIsInstance(digest, str)

        comparison = document["comparison"]
        self.assertIsInstance(comparison, dict)
        self.assertEqual(set(comparison), COMPARISON_KEYS)
        self.assertEqual(comparison["status"], "ok")
        self.assertIsInstance(comparison["path"], str)
        self.assertTrue(Path(comparison["path"]).is_absolute())
        self.assertTrue(comparison["path"].endswith("/docs/sdd/manifest.json"))
        self.assertIsInstance(comparison["docs"], dict)
        for relative, entry in comparison["docs"].items():
            self.assertIsInstance(relative, str)
            self.assertIsInstance(entry, dict)
            self.assertIn(entry["status"], {"fresh", "stale", "new", "removed"})
            if entry["status"] == "stale":
                self.assertIsInstance(entry.get("changed"), list)

        self.assertIs(document["written"], False)

    def test_feature_report_json_pins_feature_errors(self) -> None:
        result = run_helper(["check", "--root", str(fixture("feature-report")), "--json"])
        self.assertEqual(result.returncode, 1, result.stderr)
        document = parse_json(self, result)
        self.assertEqual(document["errors"], FEATURE_ERRORS)
        self.assertEqual(document["warnings"], [])


class HumanOutputTest(unittest.TestCase):
    def test_clean_check_human_output(self) -> None:
        root = fixture("clean")
        result = run_helper(["check", "--root", str(root)])
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(result.stderr, "")
        self.assertEqual(
            result.stdout,
            "# SDD-Ready Check\n"
            f"\n- Root: `{root.resolve()}`\n"
            "- Errors: 0  Warnings: 0\n"
            "\nAll checks passed.\n",
        )

    def test_stale_check_human_output_counts_and_order(self) -> None:
        result = run_helper(["check", "--root", str(fixture("stale"))])
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("- Errors: 0  Warnings: 8", result.stdout)
        warning_lines = [line for line in result.stdout.splitlines() if line.startswith("- [WARN] ")]
        self.assertEqual([line[len("- [WARN] "):] for line in warning_lines], STALE_WARNINGS)
        self.assertNotIn("[ERROR]", result.stdout)

    def test_stale_check_strict_fails_without_moving_warnings(self) -> None:
        result = run_helper(["check", "--root", str(fixture("stale")), "--strict", "--json"])
        self.assertEqual(result.returncode, 1)
        document = parse_json(self, result)
        self.assertEqual(document["errors"], [])
        self.assertEqual(document["warnings"], STALE_WARNINGS)

    def test_missing_required_doc_human_output(self) -> None:
        result = run_helper(["check", "--root", str(fixture("missing-required-doc"))])
        self.assertEqual(result.returncode, 1)
        self.assertIn("Errors: 1  Warnings: 0", result.stdout)
        self.assertIn("[ERROR] docs/INDEX.md: missing required doc", result.stdout)

    def test_allow_missing_and_strict_contract(self) -> None:
        root = str(fixture("missing-required-doc"))
        allowed = run_helper(["check", "--root", root, "--allow-missing", "--json"])
        self.assertEqual(allowed.returncode, 0, allowed.stderr)
        allowed_document = parse_json(self, allowed)
        self.assertEqual(allowed_document["errors"], [])
        self.assertEqual(
            allowed_document["warnings"],
            ["docs/INDEX.md: missing (allowed by --allow-missing)"],
        )

        strict = run_helper(
            ["check", "--root", root, "--allow-missing", "--strict", "--json"]
        )
        self.assertEqual(strict.returncode, 1)
        strict_document = parse_json(self, strict)
        self.assertEqual(strict_document["errors"], [])
        self.assertEqual(strict_document["warnings"], allowed_document["warnings"])

    def test_feature_report_human_output(self) -> None:
        result = run_helper(["check", "--root", str(fixture("feature-report"))])
        self.assertEqual(result.returncode, 1, result.stderr)
        for error in FEATURE_ERRORS:
            self.assertIn(f"- [ERROR] {error}", result.stdout)

    def test_manifest_stale_human_output(self) -> None:
        result = run_helper(["manifest", "--root", str(fixture("stale"))])
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(result.stderr, "")
        expected_lines = [
            "# Manifest",
            "- Docs with `sdd.sources`: 10",
            "- Dry run (use `--write` to save)",
            "- Fresh: 2  Stale: 8  New: 0  Removed: 0",
            "  - stale: `docs/ARCHITECTURE.md` (src/app.py)",
            "  - stale: `docs/sdd/UNKNOWNS.md` (src/app.py)",
            "\nNext: refresh only stale docs; preserve human decisions and answers.",
        ]
        positions = []
        for line in expected_lines:
            self.assertIn(line, result.stdout)
            positions.append(result.stdout.index(line))
        self.assertEqual(positions, sorted(positions))


class ManifestStateTest(unittest.TestCase):
    def test_fresh_state(self) -> None:
        result = run_helper(["manifest", "--root", str(fixture("clean")), "--json"])
        document = parse_json(self, result)
        statuses = {entry["status"] for entry in document["comparison"]["docs"].values()}
        self.assertEqual(statuses, {"fresh"})
        self.assertEqual(document["comparison"]["status"], "ok")

    def test_stale_state_and_changed_files(self) -> None:
        result = run_helper(["manifest", "--root", str(fixture("stale")), "--json"])
        document = parse_json(self, result)
        project = document["comparison"]["docs"]["docs/PROJECT.md"]
        self.assertEqual(project["status"], "stale")
        self.assertIn("src/app.py", project["changed"])

    def test_removed_state(self) -> None:
        result = run_helper(["manifest", "--root", str(fixture("missing-required-doc")), "--json"])
        document = parse_json(self, result)
        self.assertEqual(
            document["comparison"]["docs"]["docs/INDEX.md"]["status"], "removed"
        )
        human = run_helper(["manifest", "--root", str(fixture("missing-required-doc"))])
        self.assertIn("removed: `docs/INDEX.md`", human.stdout)

    def test_missing_manifest_state(self) -> None:
        with copied_fixture("clean") as root:
            (root / MANIFEST_REL).unlink()
            result = run_helper(["manifest", "--root", str(root), "--json"])
            self.assertEqual(result.returncode, 0, result.stderr)
            document = parse_json(self, result)
            self.assertEqual(document["comparison"]["status"], "missing")
            self.assertEqual(document["comparison"]["docs"], {})
            self.assertIs(document["written"], False)
            self.assertFalse((root / MANIFEST_REL).exists())

    def test_invalid_manifest_state(self) -> None:
        with copied_fixture("clean") as root:
            (root / MANIFEST_REL).write_text("{not json", encoding="utf-8")
            result = run_helper(["manifest", "--root", str(root), "--json"])
            self.assertEqual(result.returncode, 0, result.stderr)
            document = parse_json(self, result)
            self.assertEqual(document["comparison"]["status"], "invalid")
            self.assertEqual(document["comparison"]["docs"], {})
            self.assertIs(document["written"], False)

    def test_new_state_and_check_warning(self) -> None:
        with copied_fixture("clean") as root:
            old = read_manifest(root)
            old["docs"] = {}
            (root / MANIFEST_REL).write_text(json.dumps(old), encoding="utf-8")

            result = run_helper(["manifest", "--root", str(root), "--json"])
            document = parse_json(self, result)
            self.assertEqual(document["comparison"]["status"], "ok")
            self.assertTrue(document["comparison"]["docs"])
            for entry in document["comparison"]["docs"].values():
                self.assertEqual(entry["status"], "new")

            check = run_helper(["check", "--root", str(root), "--json"])
            self.assertEqual(check.returncode, 0, check.stderr)
            check_document = parse_json(self, check)
            self.assertIn(
                "docs/PROJECT.md: not in manifest; run `manifest --write`",
                check_document["warnings"],
            )

    def test_write_creates_manifest_and_resets_freshness(self) -> None:
        with copied_fixture("clean") as root:
            (root / MANIFEST_REL).unlink()
            written = run_helper(["manifest", "--root", str(root), "--write", "--json"])
            self.assertEqual(written.returncode, 0, written.stderr)
            document = parse_json(self, written)
            self.assertIs(document["written"], True)
            self.assertTrue((root / MANIFEST_REL).is_file())
            self.assertEqual(document["comparison"]["status"], "ok")
            self.assertEqual(
                {entry["status"] for entry in document["comparison"]["docs"].values()},
                {"fresh"},
            )

            check = run_helper(["check", "--root", str(root), "--json"])
            self.assertEqual(check.returncode, 0, check.stderr)
            self.assertEqual(parse_json(self, check)["warnings"], [])

            again = run_helper(["manifest", "--root", str(root), "--json"])
            again_document = parse_json(self, again)
            self.assertIs(again_document["written"], False)
            self.assertEqual(
                {entry["status"] for entry in again_document["comparison"]["docs"].values()},
                {"fresh"},
            )

    def test_write_human_output_reports_written(self) -> None:
        with copied_fixture("clean") as root:
            result = run_helper(["manifest", "--root", str(root), "--write"])
            self.assertEqual(result.returncode, 0, result.stderr)
            manifest_path = (root / MANIFEST_REL).resolve().as_posix()
            self.assertIn(f"- Written: `{manifest_path}`", result.stdout)
            self.assertIn("Manifest written (freshness reset).", result.stdout)

    def test_write_creates_missing_parent_directory(self) -> None:
        with copied_fixture("clean") as root:
            shutil.rmtree(str(root / "docs" / "sdd"))
            result = run_helper(["manifest", "--root", str(root), "--write", "--json"])
            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertTrue((root / MANIFEST_REL).is_file())
            self.assertIn("docs/PROJECT.md", read_manifest(root)["docs"])


class DryRunTest(unittest.TestCase):
    def test_dry_run_json_does_not_write(self) -> None:
        with copied_fixture("clean") as root:
            (root / MANIFEST_REL).unlink()
            result = run_helper(["manifest", "--root", str(root), "--dry-run", "--json"])
            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertEqual(result.stderr, "")
            document = parse_json(self, result)
            self.assertIs(document["written"], False)
            self.assertEqual(document["comparison"]["status"], "missing")
            self.assertFalse((root / MANIFEST_REL).exists())

    def test_dry_run_human_output_is_the_default_output(self) -> None:
        root = str(fixture("clean"))
        before = (Path(root) / MANIFEST_REL).read_bytes()
        default = run_helper(["manifest", "--root", root])
        dry_run = run_helper(["manifest", "--root", root, "--dry-run"])
        self.assertEqual(default.returncode, 0, default.stderr)
        self.assertEqual(dry_run.returncode, 0, dry_run.stderr)
        self.assertEqual(dry_run.stdout, default.stdout)
        self.assertIn("- Dry run (use `--write` to save)", dry_run.stdout)
        self.assertEqual((Path(root) / MANIFEST_REL).read_bytes(), before)

    def test_dry_run_does_not_create_a_missing_parent_directory(self) -> None:
        with copied_fixture("clean") as root:
            shutil.rmtree(str(root / "docs" / "sdd"))
            result = run_helper(["manifest", "--root", str(root), "--dry-run"])
            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertFalse((root / "docs" / "sdd").exists())

    def test_dry_run_conflicts_with_write(self) -> None:
        for argv in (
            ["manifest", "--dry-run", "--write"],
            ["manifest", "--write", "--dry-run"],
        ):
            with self.subTest(argv=argv), copied_fixture("clean") as root:
                (root / MANIFEST_REL).unlink()
                result = run_helper([argv[0], "--root", str(root)] + argv[1:])
                self.assertEqual(result.returncode, 2)
                self.assertEqual(result.stdout, "")
                self.assertIn("not allowed with argument", result.stderr)
                self.assertFalse((root / MANIFEST_REL).exists())


class InventoryBudgetTest(unittest.TestCase):
    def test_max_files_bounds_the_java_scan(self) -> None:
        with tempfile.TemporaryDirectory(prefix="sdd-ready-inventory-budget-") as location:
            root = Path(location)
            (root / "pom.xml").write_text("<project/>\n", encoding="utf-8")
            java_dir = root / "src" / "main" / "java" / "demo"
            java_dir.mkdir(parents=True)
            for index in range(6):
                (java_dir / f"Type{index}.java").write_text(
                    "class Type {}\n", encoding="utf-8"
                )

            result = run_helper(
                ["inventory", "--root", str(root), "--max-files", "2", "--json"]
            )
            self.assertEqual(result.returncode, 0, result.stderr)
            document = parse_json(self, result)
            self.assertLessEqual(document["files_scanned"], 2)
            java = document["java"]
            self.assertIsInstance(java, dict)
            assert isinstance(java, dict)
            counted = java["main_java_files"] + java["test_java_files"]
            self.assertLessEqual(
                counted,
                document["files_scanned"],
                msg="detect_java must honor the same --max-files bound as inventory",
            )


class ImportAndCopySmokeTest(unittest.TestCase):
    def test_import_smoke_without_site_packages(self) -> None:
        modules = [
            "sdd_ready_lib",
            "sdd_ready_lib.cli",
            "sdd_ready_lib.checks",
            "sdd_ready_lib.constants",
            "sdd_ready_lib.evidence",
            "sdd_ready_lib.feature_gates",
            "sdd_ready_lib.feature_provenance",
            "sdd_ready_lib.feature_reports",
            "sdd_ready_lib.frontmatter",
            "sdd_ready_lib.fsutil",
            "sdd_ready_lib.inventory",
            "sdd_ready_lib.java_inventory",
            "sdd_ready_lib.markdown",
            "sdd_ready_lib.output",
            "sdd_ready_lib.readiness",
            "sdd_ready_lib.readiness_report",
            "sdd_ready_lib.report_schema",
        ]
        code = "import " + ", ".join(modules) + "\nimport sdd_ready_lib\nprint(sdd_ready_lib.__version__)\n"
        env = os.environ.copy()
        env["PYTHONIOENCODING"] = "utf-8"
        env["PYTHONDONTWRITEBYTECODE"] = "1"
        env["PYTHONNOUSERSITE"] = "1"
        result = subprocess.run(
            [sys.executable, "-S", "-c", code],
            cwd=str(SCRIPTS_DIR),
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="replace",
            timeout=TIMEOUT_SECONDS,
            env=env,
        )
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(result.stdout, "0.3.0\n")
        self.assertEqual(result.stderr, "")

    def test_copied_skill_runs_from_a_path_with_spaces_and_non_ascii(self) -> None:
        with tempfile.TemporaryDirectory(prefix="sdd-ready copy ") as location:
            destination = Path(location) / "skill copy \u6c88"
            shutil.copytree(
                str(REPO_ROOT / "sdd-ready"),
                str(destination),
                ignore=shutil.ignore_patterns("__pycache__"),
            )
            helper = destination / "scripts" / "sdd_ready.py"
            help_result = run_helper(["--help"], cwd=destination, helper=helper, python_args=("-S",))
            self.assertEqual(help_result.returncode, 0, help_result.stderr)
            self.assertIn("inventory", help_result.stdout)

            check_result = run_helper(
                ["check", "--root", str(fixture("clean")), "--json"],
                cwd=destination,
                helper=helper,
                python_args=("-S",),
            )
            self.assertEqual(check_result.returncode, 0, check_result.stderr)
            document = parse_json(self, check_result)
            self.assertEqual(document["errors"], [])
            self.assertEqual(document["warnings"], [])


class FeatureReportFreshnessTest(unittest.TestCase):
    def test_changed_source_does_not_flag_a_point_in_time_report(self) -> None:
        with copied_fixture("feature-report-gated") as root:
            before = run_helper(["check", "--root", str(root), "--json"])
            self.assertEqual(before.returncode, 0, before.stderr)
            before_document = parse_json(self, before)
            self.assertEqual(before_document["errors"], [])
            self.assertEqual(before_document["warnings"], [])

            source = root / "src" / "app.py"
            source.write_text(
                source.read_text(encoding="utf-8") + "\n# changed after assessment\n",
                encoding="utf-8",
            )

            after = run_helper(["check", "--root", str(root), "--json"])
            self.assertEqual(after.returncode, 0, after.stderr)
            after_document = parse_json(self, after)
            self.assertEqual(after_document["errors"], [])
            feature_warnings = [
                warning
                for warning in after_document["warnings"]
                if "docs/sdd/features/" in warning
            ]
            self.assertEqual(feature_warnings, [])

    def test_deleted_cited_source_is_an_error_not_a_stale_warning(self) -> None:
        with copied_fixture("feature-report-gated") as root:
            (root / "test" / "test_app.py").unlink()
            result = run_helper(["check", "--root", str(root), "--json"])
            self.assertEqual(result.returncode, 1, result.stderr)
            document = parse_json(self, result)
            self.assertIn(
                "docs/sdd/features/gated-report/READINESS.md: missing source: "
                "sdd.sources pattern matches no files: `test/**`",
                document["errors"],
            )
            self.assertFalse(
                any(
                    "docs/sdd/features/" in warning and "refresh needed" in warning
                    for warning in document["warnings"]
                )
            )


class DeterminismTest(unittest.TestCase):
    def test_two_runs_differ_only_in_generated_at_and_git_head(self) -> None:
        root = str(fixture("clean"))
        first = parse_json(self, run_helper(["manifest", "--root", root, "--json"]))
        second = parse_json(self, run_helper(["manifest", "--root", root, "--json"]))
        for document in (first, second):
            document["manifest"]["generated_at"] = "<normalized>"
            document["manifest"]["git_head"] = "<normalized>"
        self.assertEqual(first, second)


if __name__ == "__main__":
    unittest.main()
