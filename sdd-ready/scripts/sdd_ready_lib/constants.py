"""Shared constants for the sdd-ready helper.

This module has no internal imports so every other module can depend on it
without creating a cycle.
"""
from __future__ import annotations

import re

SKIP_DIRS = {
    ".git", ".hg", ".svn", "node_modules", "vendor", "dist", "build", "out",
    ".next", ".nuxt", ".venv", "venv", "env", "__pycache__", "target",
    "coverage", ".idea", ".vscode", ".tox", ".mypy_cache", ".pytest_cache",
    ".ruff_cache", ".cache", "Pods", "DerivedData",
}

LANG_BY_EXT = {
    ".py": "Python", ".pyi": "Python",
    ".ts": "TypeScript", ".tsx": "TypeScript",
    ".js": "JavaScript", ".jsx": "JavaScript", ".mjs": "JavaScript", ".cjs": "JavaScript",
    ".go": "Go", ".rs": "Rust", ".java": "Java", ".kt": "Kotlin", ".kts": "Kotlin",
    ".cs": "C#", ".rb": "Ruby", ".php": "PHP", ".swift": "Swift",
    ".c": "C", ".h": "C/C++", ".cc": "C++", ".cpp": "C++", ".hpp": "C++",
    ".scala": "Scala", ".sh": "Shell", ".ps1": "PowerShell", ".sql": "SQL",
    ".md": "Markdown", ".vue": "Vue", ".svelte": "Svelte", ".dart": "Dart",
    ".ex": "Elixir", ".exs": "Elixir", ".clj": "Clojure", ".hs": "Haskell",
}

MANIFEST_FILES = [
    "package.json", "pnpm-lock.yaml", "yarn.lock", "package-lock.json",
    "pyproject.toml", "requirements.txt", "setup.py", "setup.cfg", "Pipfile",
    "go.mod", "go.sum", "Cargo.toml", "Cargo.lock", "pom.xml",
    "build.gradle", "build.gradle.kts", "settings.gradle", "settings.gradle.kts",
    "Gemfile", "composer.json", "mix.exs", "pubspec.yaml", "Makefile", "justfile",
    "Dockerfile", "docker-compose.yml", "docker-compose.yaml",
]

JAVA_BUILD_FILES = [
    "pom.xml", "build.gradle", "build.gradle.kts", "settings.gradle", "settings.gradle.kts",
    "gradle/libs.versions.toml",
]
JAVA_WRAPPERS = ["mvnw", "mvnw.cmd", "gradlew", "gradlew.bat"]

REQUIRED_DOCS = [
    "AGENTS.md",
    "docs/PROJECT.md",
    "docs/GLOSSARY.md",
    "docs/sdd/UNKNOWNS.md",
    "docs/sdd/AUTONOMY.md",
    "docs/QUALITY.md",
    "docs/INDEX.md",
    "docs/sdd/READINESS.md",
]

# ARCHITECTURE and DECISIONS are optional files: L3 requires their content, but
# a repo may merge them into AGENTS.md or a single decisions file. check() warns
# when they are absent; the warning is intentional.
OPTIONAL_DOCS = ["docs/ARCHITECTURE.md", "docs/DECISIONS.md"]

# The two supported domain-document layouts. A source list may cite either one;
# the checker treats them as alternatives rather than demanding both.
DOMAIN_DOC = "docs/DOMAIN.md"
DOMAIN_DIR = "docs/domain"

UNKNOWNS_OPEN_BUDGET = 30

BUDGETS = {
    "AGENTS.md": 150,
    "docs/PROJECT.md": 150,
    "docs/DOMAIN.md": 300,
    "docs/ARCHITECTURE.md": 250,
    "docs/GLOSSARY.md": 200,
    "docs/QUALITY.md": 150,
    "docs/INDEX.md": 200,
    "docs/sdd/UNKNOWNS.md": 160,
    "docs/sdd/AUTONOMY.md": 100,
    "docs/sdd/READINESS.md": 100,
}

HARD_SECRETS = [
    ("private key", re.compile(r"-----BEGIN (?:RSA |EC |OPENSSH |DSA )?PRIVATE KEY-----")),
    ("AWS access key", re.compile(r"\bAKIA[0-9A-Z]{16}\b")),
    ("GitHub token", re.compile(r"\bgh[pousr]_[A-Za-z0-9]{20,}\b")),
    ("Slack token", re.compile(r"\bxox[baprs]-[A-Za-z0-9-]{10,}\b")),
]

SOFT_SECRETS = [
    (
        "possible secret assignment",
        re.compile(
            r"(?i)\b(api[_-]?key|secret|token|password|passwd)\b\s*[:=]\s*['\"][^'\"\s]{12,}['\"]"
        ),
    ),
]

MANIFEST_REL = "docs/sdd/manifest.json"
FEATURES_DIR = "docs/sdd/features"
EVIDENCE_EXCLUDE = {
    MANIFEST_REL,
    "docs/sdd/refresh-log.md",
    "docs/sdd/STATE.md",
}

PLACEHOLDER_RE = re.compile(r"\b(TODO|TBD|FIXME)\b|待补充|待确认")
LINK_RE = re.compile(r"!?\[[^\]]*\]\(([^)]+)\)")
HEADING_RE = re.compile(r"^(#{1,6})\s+(.+?)\s*$", re.MULTILINE)
