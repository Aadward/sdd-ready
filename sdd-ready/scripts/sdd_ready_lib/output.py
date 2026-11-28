"""Console output helpers and exit codes for the sdd-ready helper."""
from __future__ import annotations

import json
import sys
from pathlib import Path
from typing import Any, Optional

EXIT_OK = 0
EXIT_FAIL = 1
EXIT_USAGE = 2

try:
    sys.stdout.reconfigure(encoding="utf-8")
except Exception:
    pass


def eprint(*args: object) -> None:
    print(*args, file=sys.stderr)


def resolve_cli_root(raw: str) -> Optional[Path]:
    """Resolve ``--root`` and emit the shared diagnostic when it is invalid."""
    root = Path(raw).resolve()
    if root.is_dir():
        return root
    eprint(f"Not a directory: {root}")
    return None


def print_json(document: Any) -> None:
    print(json.dumps(document, ensure_ascii=False, indent=2))
