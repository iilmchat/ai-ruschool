"""Аудит визуальных названий: уроки и разделы должны называться как в учебнике.

Запуск из корня репозитория::

    python scripts/naming_audit.py
    python scripts/naming_audit.py --check

Проверки:
- у каждого юнита есть каноническое русское название (без fallback на slug);
- в названии урока/раздела есть кириллица;
- названия юнитов одного курса не дублируются;
- название урока совпадает с разделом учебника (``textbookRefs[].sections``)
  или является его уточнением. Расхождения — «парафраз»: это не ошибка схемы,
  но повод сверить формулировку с оглавлением учебника.

``--check`` падает только на жёстких ошибках (fallback/латиница/дубликаты);
парафразы печатаются как отчёт.
"""

from __future__ import annotations

import argparse
import json
import re
import sys
from collections import Counter, defaultdict
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[1]
CONTENT_ROOT = ROOT / "content"
BACKEND = ROOT / "backend"

CYRILLIC = re.compile(r"[А-Яа-яЁё]")
TRAILING_GRADE = re.compile(r"\s+\d{1,2}$")
LEVEL_WORDS = re.compile(r"углублённ|углубленн|базовый|профильн", re.IGNORECASE)
GENERIC_TITLES = {
    "literature": {"Проза", "Лирика", "Повторение"},
}


def canonical_units(level: str) -> dict[tuple[str, int, str, str], tuple[int, str]]:
    if str(BACKEND) not in sys.path:
        sys.path.insert(0, str(BACKEND))
    from domains.content.catalog import (
        ADVANCED_CANONICAL_UNITS,
        CANONICAL_UNITS,
    )

    return ADVANCED_CANONICAL_UNITS if level == "advanced" else CANONICAL_UNITS


def load_lessons() -> list[dict[str, Any]]:
    lessons = []
    for path in CONTENT_ROOT.rglob("lesson-*.json"):
        data = json.loads(path.read_text(encoding="utf-8"))
        data["_path"] = path.relative_to(ROOT).as_posix()
        lessons.append(data)
    return lessons


def audit() -> tuple[list[str], list[str], dict[str, Any]]:
    lessons = load_lessons()
    errors: list[str] = []
    warnings: list[str] = []

    units: dict[tuple[str, int, str, str], list[dict[str, Any]]] = defaultdict(list)
    for lesson in lessons:
        key = (
            str(lesson["subject"]),
            int(lesson["grade"]),
            str(lesson["unit"]),
            str(lesson.get("level") or "base"),
        )
        units[key].append(lesson)

    title_by_course: dict[tuple[str, int, str], list[tuple[str, str]]] = defaultdict(list)
    for key in sorted(units):
        subject, grade, unit, level = key
        mapping = canonical_units(level)
        entry = mapping.get(key)
        if entry is None:
            errors.append(
                f"{subject} {grade} {level}: юнит {unit!r} без канонического названия "
                f"(в UI будет английский slug)"
            )
            continue
        title = entry[1]
        if not CYRILLIC.search(title):
            errors.append(f"{subject} {grade} {level}: название юнита без кириллицы: {title!r}")
        if LEVEL_WORDS.search(title):
            errors.append(
                f"{subject} {grade} {level}: в названии юнита уровень {title!r} — "
                f"уровень и класс показывает UI, а не название"
            )
        stripped = TRAILING_GRADE.sub("", title)
        if stripped != title and " до " not in title and int(title.rsplit(maxsplit=1)[-1]) == grade:
            errors.append(
                f"{subject} {grade} {level}: в названии юнита класс {title!r} — "
                f"класс задаётся курсом, а не названием"
            )
        if subject == "literature" and title in GENERIC_TITLES["literature"]:
            warnings.append(
                f"{subject} {grade} {level}: слишком общее название юнита {title!r} — "
                f"сверить с оглавлением учебника"
            )
        title_by_course[(subject, grade, level)].append((unit, title))

    for course, items in sorted(title_by_course.items()):
        counts = Counter(title for _unit, title in items)
        for title, count in counts.items():
            if count > 1:
                errors.append(
                    f"{course[0]} {course[1]} {course[2]}: название {title!r} "
                    f"повторяется у {count} юнитов"
                )

    aligned = 0
    paraphrased = 0
    no_sections = 0
    examples: list[tuple[str, str, list[str]]] = []
    for lesson in lessons:
        title = str(lesson["title"]).strip()
        sections = [
            str(section).strip()
            for ref in lesson.get("textbookRefs", [])
            for section in (ref.get("sections") or [])
        ]
        if not CYRILLIC.search(title):
            errors.append(f"{lesson['_path']}: название урока без кириллицы: {title!r}")
        if not sections:
            no_sections += 1
            continue
        if any(title == section or title in section or section in title for section in sections):
            aligned += 1
        else:
            paraphrased += 1
            if len(examples) < 15:
                examples.append((lesson["_path"], title, sections[:2]))

    stats = {
        "lessons": len(lessons),
        "units": len(units),
        "aligned": aligned,
        "paraphrased": paraphrased,
        "no_sections": no_sections,
        "examples": examples,
    }
    return errors, warnings, stats


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Аудит визуальных названий уроков/разделов")
    parser.add_argument("--check", action="store_true", help="падать на жёстких ошибках")
    args = parser.parse_args(argv)

    errors, warnings, stats = audit()
    print(
        f"Уроков: {stats['lessons']}, юнитов: {stats['units']}; "
        f"название = раздел учебника: {stats['aligned']}, "
        f"парафраз: {stats['paraphrased']}, без sections: {stats['no_sections']}"
    )
    if stats["examples"]:
        print("\nПримеры парафразов (title → sections):")
        for path, title, sections in stats["examples"]:
            print(f"- {path}: {title!r} → {sections!r}")
    if warnings:
        print("\nПредупреждения:")
        for warning in warnings:
            print(f"- {warning}")
    if errors:
        print("\nОшибки:", file=sys.stderr)
        for error in errors:
            print(f"- {error}", file=sys.stderr)
        return 1 if args.check else 0
    return 0


if __name__ == "__main__":
    sys.exit(main())
