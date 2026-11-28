"""End-to-end tests for the sdd-ready helper CLI.

Each directory under ``tests/fixtures`` that contains a ``fixture.json`` is
discovered automatically, and every declared case becomes one unittest method.
Adding a fixture therefore needs no change to this runner.
"""
from __future__ import annotations

import re
import unittest

import fixture_runner


class FixtureCLITest(unittest.TestCase):
    maxDiff = None


def _make_test(fixture_name: str, case: dict):
    def test(self: FixtureCLITest) -> None:
        fixture_runner.run_fixture_case(self, fixture_name, case)

    return test


def _load_cases() -> None:
    seen = set()
    for fixture_name, case in fixture_runner.discover_cases():
        method_name = "test_" + re.sub(
            r"[^0-9a-z_]+", "_", f"{fixture_name}_{case['id']}".lower()
        )
        if method_name in seen:
            raise AssertionError(f"duplicate fixture case id: {method_name}")
        seen.add(method_name)
        setattr(FixtureCLITest, method_name, _make_test(fixture_name, case))


_load_cases()
