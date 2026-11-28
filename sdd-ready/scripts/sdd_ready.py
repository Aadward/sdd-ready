#!/usr/bin/env python3
"""sdd-ready helper: inventory, check, manifest.

Standard library only. No network, no project scripts, no third-party packages.

Usage:
  python sdd_ready.py inventory --root .
  python sdd_ready.py check --root .
  python sdd_ready.py manifest --root . --write
  python sdd_ready.py manifest --root . --dry-run
"""
from __future__ import annotations

from sdd_ready_lib.cli import main

if __name__ == "__main__":
    raise SystemExit(main())
