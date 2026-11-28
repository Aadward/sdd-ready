"""Java inventory adapter.

This module is the only place that knows Java build-file conventions. Non-Java
inventory work belongs in ``inventory.py``.
"""
from __future__ import annotations

import re
from pathlib import Path
from typing import Dict, List, Optional

from sdd_ready_lib.constants import JAVA_BUILD_FILES, JAVA_WRAPPERS
from sdd_ready_lib.fsutil import iter_files, read_text


def detect_java(root: Path, max_files: int = 20000) -> Optional[Dict[str, object]]:
    all_files = iter_files(root, max_files)
    build_files: List[str] = [name for name in JAVA_BUILD_FILES if (root / name).is_file()]
    for path in all_files:
        if path.name in JAVA_BUILD_FILES and path.parent != root:
            try:
                rel = path.relative_to(root).as_posix()
            except ValueError:
                continue
            if rel not in build_files:
                build_files.append(rel)
    build_files = sorted(set(build_files))[:40]
    wrappers = [name for name in JAVA_WRAPPERS if (root / name).is_file()]
    if not build_files and not wrappers:
        return None
    text = "\n".join(read_text(root / name) for name in build_files)
    version = None
    for pattern in (
        r"<java\.version>\s*([^<\s]+)",
        r"<maven\.compiler\.release>\s*([^<\s]+)",
        r"<maven\.compiler\.source>\s*([^<\s]+)",
        r"<source>\s*([^<\s]+)",
        r"sourceCompatibility\s*=\s*['\"]?([^'\"\s]+)",
        r"JavaLanguageVersion\.of\(\s*(\d+)\s*\)",
        r"(?m)^\s*java\s*=\s*['\"]?(\d+)",
    ):
        match = re.search(pattern, text)
        if match:
            version = match.group(1)
            break
    modules = re.findall(r"<module>\s*([^<]+?)\s*</module>", text)
    for include_args in re.findall(r"include\s*\(([^)]*)\)", text):
        modules += re.findall(r"['\"]([^'\"]+)['\"]", include_args)
    modules += re.findall(r"(?m)^\s*include\s+['\"]([^'\"]+)['\"]", text)
    modules = sorted({item.strip() for item in modules if item.strip()})

    lower = text.lower()
    frameworks: List[str] = []
    for name, needles in {
        "Spring Boot": ["spring-boot", "spring-boot-starter", "spring.boot", "springframework.boot"],
        "Jakarta EE": ["jakartaee", "jakarta.enterprise", "jakarta.ws.rs", "payara", "glassfish"],
        "Quarkus": ["quarkus"],
        "Micronaut": ["micronaut"],
    }.items():
        if any(needle in lower for needle in needles):
            frameworks.append(name)
    runtime: List[str] = []
    for name, needles in {
        "PostgreSQL": ["postgresql"],
        "MySQL": ["mysql"],
        "H2": ["h2"],
        "Redis": ["redis"],
        "Testcontainers": ["testcontainers"],
        "Docker Compose": ["docker-compose", "docker compose"],
        "Payara/Arquillian": ["payara", "arquillian"],
    }.items():
        if any(needle in lower for needle in needles):
            runtime.append(name)

    test_command = None
    if any(item.lower().startswith("mvnw") for item in wrappers):
        test_command = "mvnw test" if "mvnw.cmd" in wrappers else "./mvnw test"
    elif any(item.lower().startswith("gradlew") for item in wrappers):
        test_command = "gradlew test" if "gradlew.bat" in wrappers else "./gradlew test"
    elif "pom.xml" in build_files:
        test_command = "mvn test"
    elif any(item.startswith("build.gradle") or item.startswith("settings.gradle") for item in build_files):
        test_command = "gradle test"

    build_command = None
    if any(item.lower().startswith("mvnw") for item in wrappers):
        build_command = "mvnw -DskipTests package" if "mvnw.cmd" in wrappers else "./mvnw -DskipTests package"
    elif any(item.lower().startswith("gradlew") for item in wrappers):
        build_command = "gradlew build -x test" if "gradlew.bat" in wrappers else "./gradlew build -x test"
    elif "pom.xml" in build_files:
        build_command = "mvn -DskipTests package"
    elif any(item.startswith("build.gradle") or item.startswith("settings.gradle") for item in build_files):
        build_command = "gradle build -x test"

    main_count = 0
    test_count = 0
    entry_points: List[str] = []
    for path in all_files:
        if path.suffix.lower() != ".java":
            continue
        try:
            rel = path.relative_to(root).as_posix()
        except ValueError:
            continue
        is_main = "/src/main/java/" in rel or rel.startswith("src/main/java/")
        is_test = "/src/test/java/" in rel or rel.startswith("src/test/java/")
        if is_main:
            main_count += 1
            if len(entry_points) < 20:
                content = read_text(path)
                if "@SpringBootApplication" in content or re.search(r"public\s+static\s+void\s+main\s*\(", content):
                    entry_points.append(rel)
        elif is_test:
            test_count += 1

    return {
        "build_files": build_files,
        "wrappers": wrappers,
        "java_version": version,
        "modules": modules,
        "frameworks": frameworks,
        "runtime": runtime,
        "build_command": build_command,
        "test_command": test_command,
        "main_java_files": main_count,
        "test_java_files": test_count,
        "entry_points": sorted(entry_points),
    }
