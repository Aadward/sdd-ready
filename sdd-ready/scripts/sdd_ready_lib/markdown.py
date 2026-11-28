"""Markdown link, heading, and code-anchor checks."""
from __future__ import annotations

import re
from pathlib import Path
from typing import List, Optional, Set

from sdd_ready_lib.constants import HEADING_RE, LINK_RE
from sdd_ready_lib.fsutil import read_text


def slugify_heading(text: str) -> str:
    text = text.strip().lower()
    text = re.sub(r"[^\w\s-]", "", text, flags=re.UNICODE)
    text = re.sub(r"\s+", "-", text)
    return text.strip("-")


def heading_slugs(text: str) -> Set[str]:
    return {slugify_heading(m.group(2)) for m in HEADING_RE.finditer(text)}


def strip_code(text: str) -> str:
    text = re.sub(r"```.*?```", "", text, flags=re.S)
    text = re.sub(r"`[^`]*`", "", text)
    return text


def check_links(root: Path, doc: Path, text: str) -> List[str]:
    errors: List[str] = []
    slugs: Optional[Set[str]] = None
    text = strip_code(text)
    for match in LINK_RE.finditer(text):
        raw = match.group(1).strip()
        if not raw or raw.startswith(("<", "#")):
            continue
        if re.match(r"^(https?|mailto|tel|data):", raw, re.IGNORECASE):
            continue
        target = raw.split("?", 1)[0]
        path_part, _, anchor = target.partition("#")
        if not path_part:
            if slugs is None:
                slugs = heading_slugs(text)
            if anchor and anchor not in slugs:
                errors.append(f"{doc}: broken local anchor #{anchor}")
            continue
        path_part = path_part.strip("<>")
        resolved = (doc.parent / path_part).resolve()
        try:
            resolved.relative_to(root.resolve())
        except ValueError:
            errors.append(f"{doc}: link escapes repo: {raw}")
            continue
        if not resolved.exists():
            errors.append(f"{doc}: broken link: {raw}")
            continue
        if anchor and resolved.suffix.lower() == ".md":
            target_slugs = heading_slugs(read_text(resolved))
            if anchor not in target_slugs:
                errors.append(f"{doc}: broken anchor: {raw}")
    return errors


ANCHOR_RE = re.compile(
    r"`([^`\s]+?\.(?:java|kt|xml|yml|yaml|properties|xhtml|js|ts|tsx|sql|gradle|kts|toml|json))"
    r"(?:#([A-Za-z0-9_.$]+))?`"
)


def resolve_anchor_path(root: Path, raw: str) -> Optional[Path]:
    raw = raw.strip().rstrip("#")
    if raw.startswith("./"):
        raw = raw[2:]
    if not raw or any(ch in raw for ch in "*?{}<>[]|"):
        return None
    direct = root / raw
    if direct.is_file():
        return direct
    # Allow package-relative anchors such as domain/model/cargo/Cargo.java.
    for base in (
        "src/main/java", "src/test/java", "src/main/resources", "src/main/webapp",
        "src/test/resources", ".github/workflows", "src/main/liberty/config", "src/main",
    ):
        matches = list((root / base).glob(f"**/{raw}"))
        if len(matches) == 1 and matches[0].is_file():
            return matches[0]
    return None


def check_code_anchors(root: Path, doc: Path, text: str) -> List[str]:
    warnings: List[str] = []
    seen: Set[str] = set()
    for match in ANCHOR_RE.finditer(text):
        raw, symbol = match.group(1).strip("`").rstrip("#"), match.group(2)
        if raw.startswith(("http://", "https://", "/")):
            continue
        if not raw or any(ch in raw for ch in "*?{}<>[]|、，；。：\"'"):
            continue
        key = raw + (f"#{symbol}" if symbol else "")
        if key in seen:
            continue
        seen.add(key)
        resolved = resolve_anchor_path(root, raw)
        if resolved is None:
            # Short filenames are often ambiguous (main vs DTO); only warn for path-like anchors.
            if "/" in raw:
                warnings.append(f"{doc}: missing code anchor `{key}`")
            continue
        if symbol:
            content = read_text(resolved)
            parts = [part for part in re.split(r"[.#]", symbol) if part]
            if parts and not all(part in content for part in parts):
                warnings.append(f"{doc}: anchor symbol not found `{key}`")
    return warnings
