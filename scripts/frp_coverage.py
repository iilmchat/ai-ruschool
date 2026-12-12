"""Отчёт о покрытии ФРП: матрица часов vs контент уроков.

Запуск из корня репозитория::

    python scripts/frp_coverage.py
    python scripts/frp_coverage.py --check

``--check`` проверяет целостность матрицы (сумма разделов и резерва равна
годовому числу часов) и валидность ссылок ``programRefs.section`` у уроков.
Массовое заполнение ``programRefs`` — отдельная задача; скрипт не падает,
если поле ещё не заполнено.
"""

from __future__ import annotations

import argparse
import json
import sys
from collections import defaultdict
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[1]
MATRIX_PATH = ROOT / "content" / "program" / "frp-matrix.json"
CONTENT_ROOT = ROOT / "content"

SUBJECT_NAMES = {
    "math": "Математика",
    "russian": "Русский язык",
    "literature": "Литература",
    "geography": "География",
}


def load_matrix() -> dict[str, Any]:
    """Прочитать матрицу ФРП."""
    return json.loads(MATRIX_PATH.read_text(encoding="utf-8"))


def collect_content() -> dict[tuple[str, int], dict[str, int]]:
    """Собрать часы/уроки по (subject, grade); base-трек отдельно."""
    stats: dict[tuple[str, int], dict[str, int]] = defaultdict(
        lambda: {"lessons": 0, "minutes": 0, "base_minutes": 0, "with_refs": 0}
    )
    for path in CONTENT_ROOT.rglob("lesson-*.json"):
        data = json.loads(path.read_text(encoding="utf-8"))
        key = (str(data["subject"]), int(data["grade"]))
        minutes = int(data.get("estimatedMinutes") or 0)
        stats[key]["lessons"] += 1
        stats[key]["minutes"] += minutes
        levels = {
            ref.get("level")
            for ref in data.get("textbookRefs", [])
            if isinstance(ref, dict)
        }
        if "base" in levels:
            stats[key]["base_minutes"] += minutes
        if data.get("programRefs"):
            stats[key]["with_refs"] += 1
    return stats


def matrix_errors(matrix: dict[str, Any]) -> list[str]:
    """Проверить целостность: sections + residual == totalHours.

    Для записей со статусом ``todo`` публикуемых разделов нет; проверяется
    согласованность чернового разбора (``draftSections``/``draftHours``).
    """
    errors: list[str] = []
    for subject, grades in matrix.get("subjects", {}).items():
        for grade, entry in grades.items():
            total = int(entry["totalHours"])
            if entry.get("sectionsStatus") == "todo":
                draft = entry.get("draftSections", [])
                draft_hours = entry.get("draftHours", {})
                parsed = sum(int(section["hours"]) for section in draft)
                if parsed != int(draft_hours.get("parsed", parsed)):
                    errors.append(
                        f"{subject} {grade}: draftSections {parsed} ч != "
                        f"draftHours.parsed {draft_hours.get('parsed')} ч"
                    )
                if int(draft_hours.get("total", total)) != total:
                    errors.append(
                        f"{subject} {grade}: draftHours.total != totalHours"
                    )
                continue
            actual = sum(int(section["hours"]) for section in entry["sections"])
            if entry.get("residual"):
                actual += int(entry["residual"]["hours"])
            if actual != total:
                errors.append(
                    f"{subject} {grade}: разделы {actual} ч != ФРП {total} ч"
                )
    return errors


def program_ref_errors(matrix: dict[str, Any]) -> list[str]:
    """Проверить, что programRefs.section существует в матрице."""
    known: dict[tuple[str, int], set[str]] = {}
    for subject, grades in matrix.get("subjects", {}).items():
        for grade, entry in grades.items():
            known[(subject, int(grade))] = {
                section["name"]
                for section in entry.get("sections", []) + entry.get("draftSections", [])
            }
    errors: list[str] = []
    for path in CONTENT_ROOT.rglob("lesson-*.json"):
        data = json.loads(path.read_text(encoding="utf-8"))
        key = (str(data["subject"]), int(data["grade"]))
        for ref in data.get("programRefs", []) or []:
            section = ref.get("section")
            if key in known and section not in known[key]:
                errors.append(
                    f"{path.relative_to(ROOT)}: раздел {section!r} не найден в матрице"
                )
    return errors


def print_report(matrix: dict[str, Any], stats: dict[tuple[str, int], dict[str, int]]) -> None:
    """Напечатать таблицу покрытия и заполнения programRefs."""
    print("| Предмет | Класс | ФРП, ч | Контент base, ч | Покрытие | programRefs |")
    print("| :--- | ---: | ---: | ---: | ---: | ---: |")
    total_frp = 0
    total_base = 0
    for subject in ("math", "russian", "literature", "geography"):
        for grade, entry in sorted(
            matrix["subjects"].get(subject, {}).items(), key=lambda item: int(item[0])
        ):
            frp_hours = int(entry["totalHours"])
            content = stats.get((subject, int(grade)), {})
            base_hours = content.get("base_minutes", 0) / 60
            total_frp += frp_hours
            total_base += base_hours
            coverage = 100 * base_hours / frp_hours if frp_hours else 0
            print(
                f"| {SUBJECT_NAMES.get(subject, subject)} | {grade} | {frp_hours} "
                f"| {base_hours:.1f} | {coverage:.1f}% "
                f"| {content.get('with_refs', 0)}/{content.get('lessons', 0)} |"
            )
    coverage = 100 * total_base / total_frp if total_frp else 0
    print(
        f"| **Итого** | — | **{total_frp}** | **{total_base:.1f}** "
        f"| **{coverage:.1f}%** | — |"
    )


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Покрытие ФРП и programRefs")
    parser.add_argument(
        "--check",
        action="store_true",
        help="проверить целостность матрицы и ссылок programRefs",
    )
    args = parser.parse_args(argv)

    matrix = load_matrix()
    stats = collect_content()
    print_report(matrix, stats)

    errors = matrix_errors(matrix)
    errors.extend(program_ref_errors(matrix))
    if errors:
        print("\nОШИБКИ:", file=sys.stderr)
        for error in errors:
            print(f"- {error}", file=sys.stderr)
        return 1 if args.check else 0
    return 0


if __name__ == "__main__":
    sys.exit(main())
