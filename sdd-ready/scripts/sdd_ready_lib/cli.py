"""Command-line parser and entry point for the sdd-ready helper."""
from __future__ import annotations

import argparse
from typing import Optional, Sequence

from sdd_ready_lib import __version__
from sdd_ready_lib.checks import cmd_check
from sdd_ready_lib.evidence import cmd_manifest
from sdd_ready_lib.inventory import cmd_inventory


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="sdd-ready helper (stdlib only)")
    parser.add_argument("--version", action="version", version=__version__)
    sub = parser.add_subparsers(dest="command", required=True)

    inv = sub.add_parser("inventory", help="detect languages, manifests, commands, entry points")
    inv.add_argument("--root", default=".")
    inv.add_argument("--max-files", type=int, default=20000)
    inv.add_argument("--json", action="store_true")
    inv.set_defaults(func=cmd_inventory)

    chk = sub.add_parser("check", help="check docs, links, budgets, secrets, unknowns")
    chk.add_argument("--root", default=".")
    chk.add_argument("--json", action="store_true")
    chk.add_argument("--strict", action="store_true", help="treat warnings as failures")
    chk.add_argument("--allow-missing", action="store_true", help="warn instead of fail on missing docs")
    chk.set_defaults(func=cmd_check)

    man = sub.add_parser("manifest", help="hash doc evidence sources and report stale docs")
    man.add_argument("--root", default=".")
    write_mode = man.add_mutually_exclusive_group()
    write_mode.add_argument("--write", action="store_true", help="write docs/sdd/manifest.json")
    write_mode.add_argument("--dry-run", action="store_true", help="report without writing (the default)")
    man.add_argument("--json", action="store_true")
    man.set_defaults(func=cmd_manifest)

    return parser


def main(argv: Optional[Sequence[str]] = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    return int(args.func(args))


if __name__ == "__main__":
    raise SystemExit(main())
