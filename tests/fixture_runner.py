"""Declarative end-to-end runner for the sdd-ready helper CLI.

A fixture is a directory under ``tests/fixtures`` that contains a
``fixture.json`` descriptor. The runner invokes the real helper as a
subprocess, so tests observe the same interface a user or CI system does.

Descriptor shape::

    {
      "description": "why this fixture exists",
      "cases": [
        {
          "id": "check-json",
          "copy_fixture": false,
          "steps": [
            {
              "argv": ["check", "--root", "{root}", "--json"],
              "expect": {
                "returncode": 0,
                "stdout_contains": ["all checks passed"],
                "stdout_not_contains": ["[ERROR]"],
                "stderr_contains": [],
                "json": {
                  "required_keys": ["errors", "warnings"],
                  "assertions": [
                    {"path": ["errors"], "op": "equals", "value": []},
                    {"path": ["warnings"], "op": "contains", "value": "stale"}
                  ]
                },
                "files_exist": ["docs/sdd/manifest.json"]
              }
            }
          ]
        }
      ]
    }

``copy_fixture`` makes a temporary copy before running the steps, so cases
that write files never modify the committed fixture. New fixtures are picked
up automatically; the runner core does not need to change.
"""
from __future__ import annotations

import json
import os
import shutil
import subprocess
import sys
import tempfile
import unittest
from collections.abc import Mapping as MappingABC
from contextlib import nullcontext
from pathlib import Path
from typing import Any, List, Mapping, Sequence, Tuple

REPO_ROOT = Path(__file__).resolve().parents[1]
HELPER = REPO_ROOT / "sdd-ready" / "scripts" / "sdd_ready.py"
FIXTURES_ROOT = Path(__file__).resolve().parent / "fixtures"
DESCRIPTOR_NAME = "fixture.json"
DEFAULT_TIMEOUT_SECONDS = 60
_MISSING = object()


def discover_cases() -> List[Tuple[str, Mapping[str, Any]]]:
    """Return ``(fixture_name, case)`` for every descriptor on disk."""
    descriptors = sorted(FIXTURES_ROOT.glob(f"*/{DESCRIPTOR_NAME}"))
    if not descriptors:
        raise AssertionError(f"no {DESCRIPTOR_NAME} files under {FIXTURES_ROOT}")

    discovered: List[Tuple[str, Mapping[str, Any]]] = []
    for descriptor in descriptors:
        data = json.loads(descriptor.read_text(encoding="utf-8"))
        if not isinstance(data, dict) or not isinstance(data.get("cases"), list):
            raise AssertionError(f"{descriptor}: expected an object with a cases list")
        for case in data["cases"]:
            if not isinstance(case, dict) or "id" not in case or "steps" not in case:
                raise AssertionError(f"{descriptor}: each case needs id and steps")
            if not isinstance(case["steps"], list) or not case["steps"]:
                raise AssertionError(f"{descriptor}: case {case['id']!r} needs at least one step")
            discovered.append((descriptor.parent.name, case))
    return discovered


def run_helper(root: Path, argv: Sequence[object]) -> subprocess.CompletedProcess:
    """Run the helper CLI with *root* substituted into ``{root}`` arguments."""
    command = [sys.executable, str(HELPER)]
    command.extend(str(arg).replace("{root}", str(root)) for arg in argv)
    env = os.environ.copy()
    env["PYTHONIOENCODING"] = "utf-8"
    env["PYTHONDONTWRITEBYTECODE"] = "1"
    return subprocess.run(
        command,
        cwd=str(root),
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace",
        timeout=DEFAULT_TIMEOUT_SECONDS,
        env=env,
    )


def _resolve_path(document: object, path: Sequence[str]) -> object:
    current = document
    for part in path:
        if isinstance(current, MappingABC):
            if part not in current:
                return _MISSING
            current = current[part]
        elif isinstance(current, list):
            try:
                current = current[int(part)]
            except (LookupError, ValueError):
                return _MISSING
        else:
            return _MISSING
    return current


def _assert_contains(
    test: unittest.TestCase, label: str, actual: object, expected: object, output: str
) -> None:
    if isinstance(actual, str):
        test.assertIn(expected, actual, msg=f"{label}: {expected!r} not in output\n{output}")
    elif isinstance(actual, list):
        test.assertIn(expected, actual, msg=f"{label}: {expected!r} not in list\n{output}")
    elif isinstance(actual, MappingABC):
        test.assertIn(expected, actual, msg=f"{label}: key {expected!r} not in object\n{output}")
    else:
        test.fail(f"{label}: cannot check containment on {type(actual).__name__}\n{output}")


def _assert_not_contains(
    test: unittest.TestCase, label: str, actual: object, expected: object, output: str
) -> None:
    if isinstance(actual, str):
        test.assertNotIn(expected, actual, msg=f"{label}: unexpected {expected!r}\n{output}")
    elif isinstance(actual, list):
        test.assertNotIn(expected, actual, msg=f"{label}: unexpected {expected!r}\n{output}")
    elif isinstance(actual, MappingABC):
        test.assertNotIn(expected, actual, msg=f"{label}: unexpected key {expected!r}\n{output}")
    else:
        test.fail(f"{label}: cannot check containment on {type(actual).__name__}\n{output}")


_TYPE_CHECKS = {
    "dict": dict,
    "list": list,
    "str": str,
    "int": int,
    "bool": bool,
    "null": type(None),
}


def _assert_json_assertion(
    test: unittest.TestCase,
    document: object,
    assertion: Mapping[str, Any],
    output: str,
) -> None:
    path = list(assertion.get("path", []))
    op = assertion.get("op")
    expected = assertion.get("value")
    actual = _resolve_path(document, path)
    label = f"JSON path {path!r}"

    if actual is _MISSING:
        test.fail(f"{label}: path not found in output\n{output}")

    if op == "equals":
        test.assertEqual(actual, expected, msg=f"{label}: wrong value\n{output}")
    elif op == "not_equals":
        test.assertNotEqual(actual, expected, msg=f"{label}: unexpected value\n{output}")
    elif op == "contains":
        _assert_contains(test, label, actual, expected, output)
    elif op == "not_contains":
        _assert_not_contains(test, label, actual, expected, output)
    elif op == "length_equals":
        test.assertEqual(len(actual), expected, msg=f"{label}: wrong length\n{output}")
    elif op == "type":
        if expected not in _TYPE_CHECKS:
            test.fail(f"{label}: unknown type assertion {expected!r}")
        test.assertIsInstance(actual, _TYPE_CHECKS[expected], msg=f"{label}: wrong type\n{output}")
    else:
        test.fail(f"{label}: unknown assertion op {op!r}")


def _assert_json(
    test: unittest.TestCase, expect: Mapping[str, Any], stdout: str, command: str
) -> None:
    try:
        document = json.loads(stdout)
    except json.JSONDecodeError as exc:
        test.fail(f"{command}: stdout is not JSON ({exc})\n{stdout}")

    required_keys = expect.get("required_keys")
    if required_keys:
        test.assertIsInstance(document, dict, msg=f"{command}: JSON root must be an object\n{stdout}")
        for key in required_keys:
            test.assertIn(key, document, msg=f"{command}: JSON root missing {key!r}\n{stdout}")

    for assertion in expect.get("assertions", []):
        _assert_json_assertion(test, document, assertion, stdout)


def _assert_step(
    test: unittest.TestCase,
    root: Path,
    step: Mapping[str, Any],
    context: str,
) -> None:
    argv = step.get("argv")
    if not isinstance(argv, list) or not argv:
        test.fail(f"{context}: step needs a non-empty argv list")

    expect = step.get("expect", {})
    if not isinstance(expect, MappingABC):
        test.fail(f"{context}: expect must be an object")

    result = run_helper(root, argv)
    output = f"command: {' '.join(str(part) for part in argv)}\nstdout:\n{result.stdout}\nstderr:\n{result.stderr}"

    expected_returncode = int(expect.get("returncode", 0))
    test.assertEqual(result.returncode, expected_returncode, msg=f"{context}: wrong exit code\n{output}")

    for needle in expect.get("stdout_contains", []):
        test.assertIn(needle, result.stdout, msg=f"{context}: missing stdout text {needle!r}\n{output}")
    for needle in expect.get("stdout_not_contains", []):
        test.assertNotIn(needle, result.stdout, msg=f"{context}: unexpected stdout text {needle!r}\n{output}")
    for needle in expect.get("stderr_contains", []):
        test.assertIn(needle, result.stderr, msg=f"{context}: missing stderr text {needle!r}\n{output}")
    for needle in expect.get("stderr_not_contains", []):
        test.assertNotIn(needle, result.stderr, msg=f"{context}: unexpected stderr text {needle!r}\n{output}")

    for relative in expect.get("files_exist", []):
        target = root / str(relative)
        test.assertTrue(target.is_file(), msg=f"{context}: expected file {relative!r}\n{output}")

    if "json" in expect:
        _assert_json(test, expect["json"], result.stdout, context)


def run_fixture_case(
    test: unittest.TestCase, fixture_name: str, case: Mapping[str, Any]
) -> None:
    """Execute every step of one declarative case."""
    fixture_dir = FIXTURES_ROOT / fixture_name
    if not fixture_dir.is_dir():
        test.fail(f"fixture directory not found: {fixture_dir}")

    copy_fixture = bool(case.get("copy_fixture", False))
    context_manager = (
        tempfile.TemporaryDirectory(prefix=f"sdd-ready-{fixture_name}-")
        if copy_fixture
        else nullcontext(str(fixture_dir))
    )

    with context_manager as location:
        root = Path(location) / fixture_name if copy_fixture else Path(location)
        if copy_fixture:
            shutil.copytree(str(fixture_dir), str(root))

        for index, step in enumerate(case["steps"], start=1):
            with test.subTest(fixture=fixture_name, case=case["id"], step=index):
                _assert_step(
                    test,
                    root,
                    step,
                    context=f"fixture={fixture_name} case={case['id']} step={index}",
                )
