"""Markdown link, heading, code-anchor, and section/table helpers."""
from __future__ import annotations

import re
from pathlib import Path
from typing import List, Optional, Set, Tuple

from sdd_ready_lib.constants import HEADING_RE, LINK_RE
from sdd_ready_lib.fsutil import read_text


def strip_emphasis(value: str) -> str:
    """Remove surrounding markdown emphasis/backticks and extra whitespace."""
    return re.sub(r"^[*_`\s]+|[*_`\s]+$", "", value.strip())


def normalize_label(value: str) -> str:
    """Lowercase, expand ``&``, and drop non-alphanumerics for label matching."""
    return re.sub(r"[^a-z0-9]+", "", value.lower().replace("&", "and"))


def _is_fence(line: str) -> bool:
    stripped = line.lstrip()
    return stripped.startswith("```") or stripped.startswith("~~~")


def iter_unfenced_lines(text: str):
    """Yield ``(line_number, line)`` outside fenced code blocks (1-based numbers)."""
    in_fence = False
    for number, line in enumerate(text.splitlines(), start=1):
        if _is_fence(line):
            in_fence = not in_fence
            continue
        if not in_fence:
            yield number, line


def split_blocks(text: str, level: int) -> Tuple[List[str], List[Tuple[str, str]]]:
    """Split *text* at headings of exactly *level*.

    Returns ``(preamble_lines, sections)`` where *preamble_lines* is everything
    before the first matching heading (including a leading H1). Headings inside
    fenced code blocks never split a section.
    """
    preamble: List[str] = []
    sections: List[Tuple[str, str]] = []
    title: Optional[str] = None
    body: List[str] = []
    in_fence = False

    def flush() -> None:
        nonlocal title, body
        if title is not None:
            sections.append((title, "\n".join(body)))
        title = None
        body = []

    for line in text.splitlines():
        if _is_fence(line):
            in_fence = not in_fence
            (body if title is not None else preamble).append(line)
            continue
        if not in_fence:
            match = re.match(r"^(#{1,6})\s+(.+?)\s*$", line)
            if match:
                hashes = match.group(1)
                if len(hashes) == level:
                    flush()
                    title = match.group(2)
                    continue
                if len(hashes) < level and title is not None:
                    flush()
                    preamble.append(line)
                    continue
        (body if title is not None else preamble).append(line)
    flush()
    return preamble, sections


def split_sections(text: str, level: int) -> List[Tuple[str, str]]:
    """Split *text* at headings of exactly *level*, ignoring fenced examples."""
    return split_blocks(text, level)[1]


def split_row(line: str) -> List[str]:
    """Split one pipe-table row, honoring escaped pipes."""
    line = line.strip()
    if line.startswith("|"):
        line = line[1:]
    if line.endswith("|") and not line.endswith("\\|"):
        line = line[:-1]
    cells: List[str] = []
    current: List[str] = []
    escaped = False
    for char in line:
        if escaped:
            current.append(char)
            escaped = False
        elif char == "\\":
            escaped = True
        elif char == "|":
            cells.append("".join(current).strip())
            current = []
        else:
            current.append(char)
    cells.append("".join(current).strip())
    return cells


def tables(text: str) -> List[Tuple[List[str], List[List[str]]]]:
    """Return ``(header, rows)`` for every pipe table outside fenced code."""
    found: List[Tuple[List[str], List[List[str]]]] = []
    block: List[str] = []
    in_fence = False

    def flush() -> None:
        if not block:
            return
        header = split_row(block[0])
        rows: List[List[str]] = []
        for raw in block[1:]:
            cells = split_row(raw)
            if cells and all(re.fullmatch(r":?-{3,}:?", cell) for cell in cells if cell):
                continue
            rows.append(cells)
        if len(header) >= 2:
            found.append((header, rows))
        block.clear()

    for line in text.splitlines():
        if _is_fence(line):
            in_fence = not in_fence
            flush()
            continue
        if not in_fence and line.strip().startswith("|"):
            block.append(line)
        else:
            flush()
    flush()
    return found


def header_index(header: List[str], label: str) -> Optional[int]:
    """Return the index of the header cell whose normalized value starts with *label*."""
    wanted = normalize_label(label)
    for index, cell in enumerate(header):
        if normalize_label(cell).startswith(wanted):
            return index
    return None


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


ANCHOR_EXTENSIONS = (
    "java", "kt", "kts", "gradle", "groovy", "xml", "yml", "yaml", "properties",
    "xhtml", "js", "jsx", "mjs", "cjs", "ts", "tsx", "sql", "py", "pyi", "go",
    "rs", "cs", "rb", "php", "swift", "scala", "c", "h", "cc", "cpp", "cxx",
    "hpp", "hh", "sh", "bash", "ps1", "ex", "exs", "clj", "hs", "dart", "vue",
    "svelte", "json", "toml",
)
ANCHOR_RE = re.compile(
    r"`([^`\s]+?\.(?:" + "|".join(ANCHOR_EXTENSIONS) + r"))"
    r"(?:#([A-Za-z0-9_.$:-]+))?`"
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
        "src", "lib", "app", "pkg", "internal", "cmd", "test", "tests", "spec",
        "specs", "__tests__",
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
