#!/usr/bin/env python3
"""Manual host load smokes for the installable ``sdd-ready`` skill.

These checks use the real host CLIs, so they are not part of unittest
discovery and they are not run in CI. Each command copies the package to a
temporary directory, loads it through the host, and removes it afterwards.

Usage::

    python tests/host_smoke.py claude
    python tests/host_smoke.py opencode

``opencode`` is usually not on PATH on Windows. Point at the desktop CLI::

    $env:OPENCODE_BIN = "$env:APPDATA\\ai.opencode.desktop\\cli\\<version>\\opencode-cli.exe"
    python tests/host_smoke.py opencode

A missing host CLI prints ``SKIP`` and exits 0. A host that finds the package
but rejects it exits 1.
"""
from __future__ import annotations

import argparse
import base64
import contextlib
import json
import os
import shutil
import socket
import subprocess
import sys
import tempfile
import time
import urllib.error
import urllib.request
from pathlib import Path
from typing import Iterator, Optional

REPO_ROOT = Path(__file__).resolve().parents[1]
SKILL_DIR = REPO_ROOT / "sdd-ready"
FIXED_PASSWORD = "sdd-ready-smoke"


@contextlib.contextmanager
def workspace(prefix: str) -> Iterator[Path]:
    """A temporary directory whose cleanup never masks the smoke result."""
    location = Path(tempfile.mkdtemp(prefix=prefix))
    try:
        yield location
    finally:
        shutil.rmtree(str(location), ignore_errors=True)


def copy_skill(destination: Path) -> None:
    shutil.copytree(str(SKILL_DIR), str(destination))


def terminate_tree(process: subprocess.Popen) -> None:
    if process.poll() is not None:
        return
    if os.name == "nt":
        subprocess.run(
            ["taskkill", "/F", "/T", "/PID", str(process.pid)],
            capture_output=True,
            check=False,
        )
    else:
        process.terminate()
    try:
        process.wait(timeout=10)
    except subprocess.TimeoutExpired:
        process.kill()
        process.wait(timeout=10)


def claude_smoke() -> int:
    binary = shutil.which("claude")
    if binary is None:
        print("SKIP: claude CLI not found on PATH")
        return 0

    with workspace("sdd-ready-claude-") as location:
        plugin = location / "plugin"
        (plugin / ".claude-plugin").mkdir(parents=True)
        (plugin / "skills").mkdir()
        copy_skill(plugin / "skills" / "sdd-ready")
        manifest = {
            "name": "sdd-ready-smoke",
            "version": "0.0.0",
            "description": "Temporary wrapper used to validate the sdd-ready skill package.",
            "author": {"name": "sdd-ready maintainers"},
        }
        (plugin / ".claude-plugin" / "plugin.json").write_text(
            json.dumps(manifest), encoding="utf-8"
        )
        result = subprocess.run(
            [binary, "plugin", "validate", str(plugin), "--strict"],
            cwd=str(plugin),
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="replace",
            timeout=120,
        )
        output = result.stdout + result.stderr
        print(output.strip())
        if result.returncode != 0:
            print("FAIL: Claude Code rejected the skill package")
            return 1
        if "Validation passed" not in output:
            print("FAIL: Claude Code did not report a passing skill validation")
            return 1
        print(
            "PASS: Claude Code validated the skill package with the offline "
            "plugin validator (no model call)"
        )
        return 0


def find_opencode() -> Optional[str]:
    override = os.environ.get("OPENCODE_BIN")
    if override:
        return override
    for name in ("opencode", "opencode-cli"):
        found = shutil.which(name)
        if found:
            return found
    return None


def free_port() -> int:
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as sock:
        sock.bind(("127.0.0.1", 0))
        return int(sock.getsockname()[1])


def request(
    url: str,
    method: str = "GET",
    body: Optional[dict] = None,
) -> tuple[int, bytes]:
    data = None if body is None else json.dumps(body).encode("utf-8")
    headers = {
        "Authorization": "Basic "
        + base64.b64encode(f"opencode:{FIXED_PASSWORD}".encode("utf-8")).decode("ascii")
    }
    if data is not None:
        headers["Content-Type"] = "application/json"
    req = urllib.request.Request(url, data=data, method=method, headers=headers)
    with urllib.request.urlopen(req, timeout=10) as response:
        return response.status, response.read()


def wait_for_server(base_url: str, process: subprocess.Popen, log_path: Path) -> None:
    deadline = time.time() + 30
    while time.time() < deadline:
        if process.poll() is not None:
            raise RuntimeError(
                f"opencode serve exited early:\n{log_path.read_text(encoding='utf-8', errors='replace')}"
            )
        try:
            status, _ = request(base_url + "/api/location")
            if status == 200:
                return
        except (urllib.error.URLError, ConnectionError, TimeoutError):
            pass
        time.sleep(0.5)
    raise RuntimeError(
        f"opencode serve did not become ready:\n{log_path.read_text(encoding='utf-8', errors='replace')}"
    )


def opencode_smoke() -> int:
    binary = find_opencode()
    if binary is None:
        print(
            "SKIP: opencode CLI not found; set OPENCODE_BIN to the desktop "
            "opencode-cli executable"
        )
        return 0

    with workspace("sdd-ready-opencode-") as root:
        skills = root / ".opencode" / "skills"
        skills.mkdir(parents=True)
        copy_skill(skills / "sdd-ready")
        log_path = root / "opencode-serve.log"
        port = free_port()
        base_url = f"http://127.0.0.1:{port}"
        env = os.environ.copy()
        env["OPENCODE_PASSWORD"] = FIXED_PASSWORD
        env["OPENCODE_SERVER_PASSWORD"] = FIXED_PASSWORD

        with log_path.open("w", encoding="utf-8") as log:
            process = subprocess.Popen(
                [binary, "serve", "--hostname", "127.0.0.1", "--port", str(port)],
                cwd=str(root),
                stdout=log,
                stderr=subprocess.STDOUT,
                env=env,
            )
            try:
                wait_for_server(base_url, process, log_path)
                status, body = request(base_url + "/api/session", "POST", {})
                if status != 200:
                    print(f"FAIL: session creation returned HTTP {status}")
                    return 1
                session_id = json.loads(body.decode("utf-8"))["data"]["id"]
                status, _ = request(
                    base_url + f"/api/experimental/session/{session_id}/skill",
                    "POST",
                    {"id": "sdd-ready", "resume": False},
                )
                if status not in (200, 204):
                    print(f"FAIL: skill activation returned HTTP {status}")
                    return 1
                print("PASS: OpenCode discovered and activated the skill package")
                return 0
            finally:
                terminate_tree(process)


def main(argv: Optional[list] = None) -> int:
    for stream in (sys.stdout, sys.stderr):
        if hasattr(stream, "reconfigure"):
            stream.reconfigure(encoding="utf-8", errors="replace")
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("host", choices=("claude", "opencode"))
    args = parser.parse_args(argv)
    if args.host == "claude":
        return claude_smoke()
    return opencode_smoke()


if __name__ == "__main__":
    sys.exit(main())
