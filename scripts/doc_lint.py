#!/usr/bin/env python3
"""doc-lint гейт ai-ruschool (S-01): документы не должны расходиться с фактом.

Проверки (независимы, ошибки агрегируются, на первой не останавливаемся):
  A) относительные ссылки в README.md и docs/**/*.md указывают на существующие файлы;
  B) версии совпадают: backend/pyproject.toml, frontend/package.json,
     backend/app/__init__.py (__version__), шапка README («Версия: vX.Y.Z»);
  C) счётчики в README: тесты backend/frontend, Alembic head и число миграций
     (--tests-count auto|N — упрощённый подсчёт по исходникам, без pytest);
  D) CHANGELOG.md содержит секцию [Unreleased].

CLI:
    python scripts/doc_lint.py [--root PATH] [--tests-count auto|N]
                               [--skip-tests-count]

Вывод: одна строка на проверку ([ok]/[FAIL]) и итог
`doc-lint: N checks, M failed`. Код возврата: 0 — всё ok; 1 — есть FAIL.
Только stdlib, Python 3.11+, без сети и БД (RULES § 3.7/§ 3.9, ADR-009).
"""

import argparse
import json
import re
import sys
import tomllib
from pathlib import Path

LINK_RE = re.compile(r"\[[^\]]*\]\(([^)\s]+)\)")
README_VERSION_RE = re.compile(r"\*\*Версия:\*\*\s*v?(\d+\.\d+\.\d+)")
INIT_VERSION_RE = re.compile(r'__version__\s*=\s*"([^"]+)"')
BACKEND_TEST_RE = re.compile(r"^(?:async\s+)?def\s+test_", re.MULTILINE)
FRONTEND_TEST_RE = re.compile(r"\b(?:it|test)\s*\(")
REVISION_RE = re.compile(r'^revision(?::\s*str)?\s*=\s*"([^"]+)"', re.MULTILINE)
DOWN_REVISION_RE = re.compile(r"^down_revision(?::[^=]+)?\s*=\s*(.+)$", re.MULTILINE)

README_COUNT_PATTERNS: dict[str, re.Pattern[str]] = {
    "backend": re.compile(r"Тесты backend\s*\|\s*\*\*(\d+) passed\*\*"),
    "frontend": re.compile(r"Тесты frontend\s*\|\s*\*\*(\d+) passed\*\*"),
}
README_ALEMBIC_RE = re.compile(r"Alembic head\s*\|\s*\*\*([0-9a-z_]+)\*\* \((\d+)\)")


def read_text(path: Path) -> str:
    """Прочитать UTF-8-текст (ожидаемая кодировка всех доков)."""
    return path.read_text(encoding="utf-8")


def check_links(root: Path) -> list[str]:
    """A) Относительные ссылки README/docs ведут на существующие файлы."""
    errors: list[str] = []
    targets = [root / "README.md", *sorted((root / "docs").rglob("*.md"))]
    for md in targets:
        if not md.is_file():
            errors.append(f"отсутствует файл {md.relative_to(root)}")
            continue
        for match in LINK_RE.finditer(read_text(md)):
            link = match.group(1)
            if link.startswith(("http://", "https://", "mailto:", "#")):
                continue
            path_part = link.split("#", 1)[0]
            if not path_part:
                continue
            resolved = (md.parent / path_part).resolve()
            if not resolved.exists():
                errors.append(f"{md.relative_to(root)}: битая ссылка «{link}»")
    return errors


def check_versions(root: Path) -> list[str]:
    """B) Версия едина во всех источниках (pyproject/package.json/__init__/README)."""
    sources: dict[str, str | None] = {}
    pyproject = tomllib.loads(read_text(root / "backend" / "pyproject.toml"))
    sources["backend/pyproject.toml"] = str(pyproject["project"]["version"])
    package = json.loads(read_text(root / "frontend" / "package.json"))
    sources["frontend/package.json"] = str(package["version"])
    init_match = INIT_VERSION_RE.search(read_text(root / "backend" / "app" / "__init__.py"))
    sources["backend/app/__init__.py"] = init_match.group(1) if init_match else None
    readme_match = README_VERSION_RE.search(read_text(root / "README.md"))
    sources["README.md"] = readme_match.group(1) if readme_match else None

    errors: list[str] = []
    values = set(sources.values())
    if None in values or len(values) != 1:
        for name, value in sources.items():
            errors.append(f"версия {name}: {value!r} (ожидалось единое X.Y.Z)")
    return errors


def count_backend_tests(root: Path) -> int:
    """Упрощённый подсчёт backend-тестов: def test_* в backend/tests."""
    total = 0
    for path in (root / "backend" / "tests").rglob("*.py"):
        total += len(BACKEND_TEST_RE.findall(read_text(path)))
    return total


def count_frontend_tests(root: Path) -> int:
    """Упрощённый подсчёт frontend-тестов: it(/test( в *.test.ts(x)."""
    total = 0
    for path in (root / "frontend" / "src").rglob("*.test.ts*"):
        total += len(FRONTEND_TEST_RE.findall(read_text(path)))
    return total


def alembic_state(root: Path) -> tuple[list[str], int]:
    """Head графа миграций (ревизии без потомков) и число миграций."""
    revisions: list[str] = []
    downs: set[str] = set()
    for path in sorted((root / "backend" / "migrations" / "versions").glob("*.py")):
        text = read_text(path)
        rev_match = REVISION_RE.search(text)
        if rev_match:
            revisions.append(rev_match.group(1))
        down_match = DOWN_REVISION_RE.search(text)
        if down_match:
            downs.update(re.findall(r'"([^"]+)"', down_match.group(1)))
    heads = [rev for rev in revisions if rev not in downs]
    return heads, len(revisions)


def check_counters(root: Path, tests_count: str) -> list[str]:
    """C) Счётчики тестов/миграций в README совпадают с исходниками."""
    errors: list[str] = []
    readme = read_text(root / "README.md")
    backend_actual = (
        count_backend_tests(root) if tests_count == "auto" else int(tests_count)
    )
    frontend_actual = count_frontend_tests(root)
    actual = {"backend": backend_actual, "frontend": frontend_actual}
    for name, pattern in README_COUNT_PATTERNS.items():
        match = pattern.search(readme)
        if not match:
            errors.append(f"README: нет маркера «Тесты {name} | **N passed**»")
            continue
        declared = int(match.group(1))
        if declared != actual[name]:
            errors.append(
                f"README: Тесты {name} = {declared}, фактически {actual[name]}"
            )
    heads, count = alembic_state(root)
    alembic_match = README_ALEMBIC_RE.search(readme)
    if not alembic_match:
        errors.append("README: нет маркера «Alembic head **<head>** (<count>)»")
    else:
        declared_head, declared_count = alembic_match.group(1), int(alembic_match.group(2))
        if len(heads) != 1 or heads[0] != declared_head:
            errors.append(f"README: Alembic head {declared_head}, фактически {heads}")
        if declared_count != count:
            errors.append(f"README: миграций {declared_count}, фактически {count}")
    return errors


def check_changelog(root: Path) -> list[str]:
    """D) CHANGELOG содержит секцию [Unreleased] (Keep a Changelog)."""
    text = read_text(root / "CHANGELOG.md")
    if "## [Unreleased]" not in text:
        return ["CHANGELOG.md: нет секции ## [Unreleased]"]
    return []


def main() -> int:
    """Прогнать проверки и вернуть код возврата (0 — ok, 1 — есть FAIL)."""
    # Windows-консоль может быть не UTF-8; вывод скрипта — всегда UTF-8.
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    parser = argparse.ArgumentParser(description="doc-lint ai-ruschool")
    parser.add_argument("--root", default=".", help="корень репозитория")
    parser.add_argument(
        "--tests-count",
        default="auto",
        help="auto — считать по исходникам; N — явное число backend-тестов",
    )
    parser.add_argument(
        "--skip-tests-count", action="store_true", help="пропустить проверку счётчиков"
    )
    args = parser.parse_args()
    root = Path(args.root).resolve()

    checks: list[tuple[str, list[str]]] = [
        ("A: относительные ссылки", check_links(root)),
        ("B: единая версия", check_versions(root)),
    ]
    if not args.skip_tests_count:
        if args.tests_count != "auto" and not args.tests_count.isdigit():
            print(f"[FAIL] --tests-count: ожидалось auto|N, получено {args.tests_count!r}")
            return 1
        checks.append(("C: счётчики тестов/миграций", check_counters(root, args.tests_count)))
    checks.append(("D: CHANGELOG [Unreleased]", check_changelog(root)))

    failed = 0
    for title, errors in checks:
        if errors:
            failed += 1
            print(f"[FAIL] {title}")
            for error in errors:
                print(f"       {error}")
        else:
            print(f"[ok] {title}")
    print(f"doc-lint: {len(checks)} checks, {failed} failed")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
