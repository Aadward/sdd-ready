"""Small, explicit frontmatter subset (avoids a YAML dependency)."""
from __future__ import annotations

from typing import Dict, Optional, Tuple


def parse_scalar(value: str) -> object:
    value = value.strip()
    if not value:
        return ""
    if (value.startswith('"') and value.endswith('"')) or (value.startswith("'") and value.endswith("'")):
        return value[1:-1]
    if value.startswith("[") and value.endswith("]"):
        inner = value[1:-1].strip()
        if not inner:
            return []
        return [parse_scalar(part) for part in inner.split(",")]
    low = value.lower()
    if low in ("true", "yes", "on"):
        return True
    if low in ("false", "no", "off"):
        return False
    if low in ("null", "~"):
        return None
    return value


def parse_frontmatter(text: str) -> Tuple[Dict[str, object], str]:
    lines = text.splitlines()
    if not lines or lines[0].strip() != "---":
        return {}, text
    end = None
    for i in range(1, len(lines)):
        if lines[i].strip() == "---":
            end = i
            break
    if end is None:
        return {}, text
    fm_lines = lines[1:end]
    body = "\n".join(lines[end + 1 :])

    data: Dict[str, object] = {}
    in_sdd = False
    current_list: Optional[str] = None

    for raw in fm_lines:
        if not raw.strip() or raw.lstrip().startswith("#"):
            continue
        if raw.startswith("sdd:"):
            in_sdd = True
            data["sdd"] = {}
            current_list = None
            continue
        if not in_sdd:
            continue
        if raw and not raw[0].isspace():
            break
        stripped = raw.strip()
        if stripped.startswith("- "):
            if current_list is not None:
                sdd = data["sdd"]
                if isinstance(sdd, dict):
                    sdd.setdefault(current_list, [])
                    val = sdd[current_list]
                    if isinstance(val, list):
                        val.append(parse_scalar(stripped[2:]))
            continue
        if ":" in stripped:
            key, value = stripped.split(":", 1)
            key = key.strip()
            value = value.strip()
            sdd = data["sdd"]
            if not isinstance(sdd, dict):
                continue
            if value == "":
                sdd[key] = []
                current_list = key
            else:
                sdd[key] = parse_scalar(value)
                current_list = None
    return data, body


def sdd_meta(text: str) -> Dict[str, object]:
    data, _ = parse_frontmatter(text)
    meta = data.get("sdd")
    return meta if isinstance(meta, dict) else {}
