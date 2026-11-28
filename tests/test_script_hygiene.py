"""Static and runtime hygiene checks for the sdd-ready helper.

The helper is part of an installable skill, so it must remain standard-library
only and must never touch the network. ``subprocess`` is allowed: the helper
uses it only for ``git rev-parse``.
"""
from __future__ import annotations

import ast
import os
import re
import subprocess
import sys
import unittest
from pathlib import Path
from typing import Set

REPO_ROOT = Path(__file__).resolve().parents[1]
SCRIPTS_DIR = REPO_ROOT / "sdd-ready" / "scripts"
LIB_DIR = SCRIPTS_DIR / "sdd_ready_lib"
HELPER = SCRIPTS_DIR / "sdd_ready.py"
ADR = REPO_ROOT / "docs" / "adr" / "0001-helper-cli-modules.md"
CLEAN_FIXTURE = Path(__file__).resolve().parent / "fixtures" / "clean"
TIMEOUT_SECONDS = 60
MODULE_LINE_BUDGET = 300

# Deliberately curated for Python 3.9, which has no sys.stdlib_module_names.
# Adding a new runtime import must update this list in review.
ALLOWED_STDLIB = {
    "__future__",
    "argparse",
    "collections",
    "contextlib",
    "datetime",
    "glob",
    "hashlib",
    "json",
    "os",
    "pathlib",
    "re",
    "subprocess",
    "sys",
    "typing",
}
FORBIDDEN_NETWORK = {
    "asyncio",
    "ftplib",
    "http",
    "httpx",
    "requests",
    "socket",
    "ssl",
    "urllib",
    "webbrowser",
}


def helper_sources() -> Set[Path]:
    return {path for path in SCRIPTS_DIR.rglob("*.py") if path.is_file()}


def import_roots(path: Path) -> Set[str]:
    tree = ast.parse(path.read_text(encoding="utf-8"), filename=str(path))
    roots: Set[str] = set()
    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            roots.update(alias.name.split(".")[0] for alias in node.names)
        elif isinstance(node, ast.ImportFrom):
            if node.level:
                continue
            if node.module:
                roots.add(node.module.split(".")[0])
    return roots


def run_driver(code: str, extra_env: dict) -> subprocess.CompletedProcess:
    env = os.environ.copy()
    env["PYTHONIOENCODING"] = "utf-8"
    env["PYTHONDONTWRITEBYTECODE"] = "1"
    env["PYTHONNOUSERSITE"] = "1"
    env.update(extra_env)
    return subprocess.run(
        [sys.executable, "-S", "-c", code],
        cwd=str(SCRIPTS_DIR),
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace",
        timeout=TIMEOUT_SECONDS,
        env=env,
    )


class StdlibOnlyTest(unittest.TestCase):
    def test_every_helper_import_is_stdlib_or_internal(self) -> None:
        sources = helper_sources()
        self.assertTrue(sources, f"no Python sources under {SCRIPTS_DIR}")
        for path in sorted(sources):
            with self.subTest(path=str(path.relative_to(REPO_ROOT))):
                roots = import_roots(path)
                unexpected = {
                    root
                    for root in roots
                    if root != "sdd_ready_lib"
                    and not root.startswith("sdd_ready_lib.")
                    and root not in ALLOWED_STDLIB
                }
                self.assertEqual(
                    unexpected,
                    set(),
                    f"{path}: non-stdlib imports {sorted(unexpected)}; "
                    "third-party runtime dependencies are not allowed",
                )

    def test_no_network_module_is_imported(self) -> None:
        for path in sorted(helper_sources()):
            with self.subTest(path=str(path.relative_to(REPO_ROOT))):
                roots = import_roots(path)
                self.assertEqual(roots & FORBIDDEN_NETWORK, set(), f"{path}: network import")

    def test_launcher_imports_the_sibling_package(self) -> None:
        tree = ast.parse(HELPER.read_text(encoding="utf-8"), filename=str(HELPER))
        modules = set()
        for node in ast.walk(tree):
            if isinstance(node, ast.ImportFrom) and node.module:
                modules.add(node.module)
        self.assertIn("sdd_ready_lib.cli", modules)


class ModuleBudgetTest(unittest.TestCase):
    """The module split stays real and the ADR records the current sizes."""

    def test_every_helper_module_is_under_300_physical_lines(self) -> None:
        modules = sorted(LIB_DIR.glob("*.py"))
        self.assertTrue(modules, f"no modules under {LIB_DIR}")
        for path in modules:
            with self.subTest(module=path.name):
                line_count = len(path.read_text(encoding="utf-8").splitlines())
                self.assertLessEqual(
                    line_count,
                    MODULE_LINE_BUDGET,
                    f"{path.name} is {line_count} physical lines; split it instead of raising the budget",
                )

    def test_adr_records_the_current_module_sizes(self) -> None:
        sizes = {
            path.name: len(path.read_text(encoding="utf-8").splitlines())
            for path in LIB_DIR.glob("*.py")
        }
        largest_name, largest_size = max(sizes.items(), key=lambda item: item[1])
        total = sum(sizes.values())
        adr = ADR.read_text(encoding="utf-8")

        largest = re.search(
            r"largest\s+module\s+is\s+`([^`]+)`\s+at\s+(\d+)\s+lines", adr
        )
        self.assertIsNotNone(largest, msg="ADR must state the largest module and its line count")
        assert largest is not None
        self.assertEqual(largest.group(1), largest_name)
        self.assertEqual(int(largest.group(2)), largest_size)

        recorded_total = re.search(r"package totals ([\d,]+) physical lines", adr)
        self.assertIsNotNone(recorded_total, msg="ADR must state the package total")
        assert recorded_total is not None
        self.assertEqual(int(recorded_total.group(1).replace(",", "")), total)

        recorded_modules = re.search(r"across (\d+) modules", adr)
        self.assertIsNotNone(recorded_modules, msg="ADR must state the module count")
        assert recorded_modules is not None
        self.assertEqual(int(recorded_modules.group(1)), len(sizes))


class NoNetworkRuntimeTest(unittest.TestCase):
    def test_each_command_runs_with_network_events_blocked(self) -> None:
        driver = """
import os
import runpy
import sys


def block_network(event, args):
    if event.startswith("socket.") or event.startswith("http.client.") or event == "urllib.Request":
        raise RuntimeError("network access attempted: " + event)


sys.addaudithook(block_network)
scripts = os.environ["SDD_SCRIPTS"]
sys.path.insert(0, scripts)
helper = os.path.join(scripts, "sdd_ready.py")
root = os.environ["SDD_CLEAN_ROOT"]
for command in ("inventory", "check", "manifest"):
    sys.argv = ["sdd_ready.py", command, "--root", root, "--json"]
    try:
        runpy.run_path(helper, run_name="__main__")
    except SystemExit as exc:
        code = exc.code if isinstance(exc.code, int) else (0 if exc.code is None else 1)
        if code != 0:
            raise SystemExit("command %s exited with %s" % (command, code))
print("network-blocked-ok")
"""
        result = run_driver(
            driver,
            {
                "SDD_SCRIPTS": str(SCRIPTS_DIR),
                "SDD_CLEAN_ROOT": str(CLEAN_FIXTURE),
            },
        )
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("network-blocked-ok", result.stdout)
        self.assertEqual(result.stderr, "")


if __name__ == "__main__":
    unittest.main()
