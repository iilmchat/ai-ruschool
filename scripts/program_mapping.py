"""Генерация docs/PROGRAM-MAPPING.md из content/program/frp-matrix.json.

Запуск из корня репозитория::

    python scripts/program_mapping.py
"""

from __future__ import annotations

import json
from collections import defaultdict
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[1]
MATRIX_PATH = ROOT / "content" / "program" / "frp-matrix.json"
CONTENT_ROOT = ROOT / "content"
OUT_PATH = ROOT / "docs" / "PROGRAM-MAPPING.md"

SUBJECTS = ("math", "russian", "literature", "geography")
SUBJECT_NAMES = {
    "math": "Математика",
    "russian": "Русский язык",
    "literature": "Литература",
    "geography": "География",
}


def collect_content() -> dict[tuple[str, int], dict[str, int]]:
    """Часы и число уроков по (subject, grade); base-трек отдельно."""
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


def build(matrix: dict[str, Any], stats: dict[tuple[str, int], dict[str, int]]) -> str:
    lines: list[str] = []
    w = lines.append

    w("# PROGRAM-MAPPING — матрица ФРП и покрытие контента")
    w("")
    w("**Дата:** 2026-12-12 · **Статус:** рабочий источник истины по разделам ФРП и часам")
    w("**Данные:** [`content/program/frp-matrix.json`](../content/program/frp-matrix.json)")
    w(
        "**Связанные документы:** [METHODOLOGY.md](METHODOLOGY.md) · "
        "[CONTENT_MODEL.md](CONTENT_MODEL.md) · [FOOP-COMPLIANCE.md](FOOP-COMPLIANCE.md)"
    )
    w("")
    w("---")
    w("")
    w("## § 1. Назначение")
    w("")
    w(
        "Матрица связывает **раздел федеральной рабочей программы (ФРП)** с часами "
        "и контентом платформы. Это основа тематического планирования: каждый урок "
        "должен иметь `programRefs` (ФООП → ФРП → раздел → тема → часы), см. "
        "[CONTENT_MODEL.md](CONTENT_MODEL.md) § 2.3."
    )
    w("")
    w(
        "`totalHours` — официальное годовое число часов ФРП (сверено с итоговыми "
        "строками программ). `sections` публикуются только при `sectionsStatus: ok`, "
        "когда сумма разделов и `residual` равна `totalHours`. Там, где автоматическое "
        "извлечение неполное (`sectionsStatus: todo`), разделы не публикуются: "
        "черновой разбор лежит в `draftSections` и требует ручной сверки по PDF ФРП."
    )
    w("")
    w("## § 2. Покрытие: сводка")
    w("")
    w(
        "Считается только **базовый трек** (advanced — параллельный, не добавляется "
        "к учебному плану)."
    )
    w("")
    w("| Предмет | Класс | Часов ФРП | Часов контента (base) | Покрытие | Статус |")
    w("| :--- | ---: | ---: | ---: | ---: | :--- |")
    total_frp = 0
    total_base = 0.0
    total_no_geo_soo = 0
    for subject in SUBJECTS:
        for grade in sorted(matrix["subjects"].get(subject, {}), key=int):
            entry = matrix["subjects"][subject][grade]
            frp_hours = int(entry["totalHours"])
            content = stats.get((subject, int(grade)), {})
            base_hours = content.get("base_minutes", 0) / 60
            total_frp += frp_hours
            total_base += base_hours
            if not (subject == "geography" and int(grade) >= 10):
                total_no_geo_soo += frp_hours
            coverage = 100 * base_hours / frp_hours if frp_hours else 0
            mark = "✅" if coverage >= 80 else "⚠️" if coverage >= 40 else "❌"
            w(
                f"| {SUBJECT_NAMES[subject]} | {grade} | {frp_hours} | {base_hours:.1f} "
                f"| {coverage:.1f}% | {mark} |"
            )
    coverage_total = 100 * total_base / total_frp if total_frp else 0
    w(
        f"| **Итого** | — | **{total_frp}** | **{total_base:.1f}** "
        f"| **{coverage_total:.1f}%** | ❌ |"
    )
    w("")
    w(
        f"> Без географии 10–11 (контента нет): **{total_no_geo_soo} ч** ФРП и "
        f"**{100 * total_base / total_no_geo_soo:.1f}%** покрытия — это цифра из "
        "[FOOP-COMPLIANCE.md](FOOP-COMPLIANCE.md). География СОО — обязательный "
        "предмет базового уровня (34 ч/год), поэтому в общую матрицу она включена."
    )
    w("")
    w("> Порог: ✅ ≥ 80 %, ⚠️ 40–79 %, ❌ < 40 %.")
    w("")
    w("## § 3. Заполнение `programRefs`")
    w("")
    w("| Предмет | Уроков | С `programRefs` |")
    w("| :--- | ---: | ---: |")
    for subject in SUBJECTS:
        lessons = sum(v["lessons"] for k, v in stats.items() if k[0] == subject)
        with_refs = sum(v["with_refs"] for k, v in stats.items() if k[0] == subject)
        w(f"| {SUBJECT_NAMES[subject]} | {lessons} | {with_refs} |")
    w("")
    w(
        "Поле добавлено в схему и модель; массовый backfill 932 уроков — отдельная "
        "задача (P0-2 в [FOOP-COMPLIANCE.md](FOOP-COMPLIANCE.md)). Пока заполнен "
        "только пример `math/grade-01/unit-01/lesson-01.json`."
    )
    w("")
    w("---")
    w("")
    w("## § 4. Разделы ФРП по предметам")
    w("")
    for subject in SUBJECTS:
        w(f"### {SUBJECT_NAMES[subject]}")
        w("")
        for grade in sorted(matrix["subjects"].get(subject, {}), key=int):
            entry = matrix["subjects"][subject][grade]
            w(f"#### {grade} класс — {entry['totalHours']} ч")
            w("")
            w(f"*{entry['foop']} · {entry['frp']}*")
            w("")
            if entry.get("sectionsStatus") == "ok":
                w("| № | Раздел ФРП | Часы |")
                w("| :--- | :--- | ---: |")
                for section in entry.get("sections", []):
                    w(
                        f"| {section.get('num') or '—'} | {section['name']} "
                        f"| {section['hours']} |"
                    )
                if entry.get("residual"):
                    w(
                        f"| — | {entry['residual']['name']} (расчётно) "
                        f"| {entry['residual']['hours']} |"
                    )
                w("")
            else:
                draft = entry.get("draftHours", {})
                w(
                    "> ⚠️ **TODO:** разделы не извлечены автоматически полностью "
                    f"(черновой разбор: {len(entry.get('draftSections', []))} строк, "
                    f"{draft.get('parsed', '?')} ч из {entry['totalHours']} ч). "
                    "Требуется ручная сверка по PDF ФРП; до сверки годовые часы "
                    "использовать можно, разбивку по разделам — нет."
                )
                w("")
    w("---")
    w("")
    w("## § 5. Обновление")
    w("")
    w(
        "1. При изменении ФРП — обновить `content/program/frp-matrix.json`, затем "
        "перегенерировать этот файл: `python scripts/program_mapping.py`."
    )
    w(
        "2. При добавлении урока — заполнить `programRefs` (раздел и часы берутся "
        "из матрицы; для `sectionsStatus: todo` — после ручной сверки)."
    )
    w("3. Проверка целостности и ссылок: `python scripts/frp_coverage.py --check`.")
    w(
        "4. Регламент сверки — раз в год (август) и при каждом приказе об изменениях "
        "ФООП/ФРП."
    )
    w("")
    return "\n".join(lines)


def main() -> None:
    matrix = json.loads(MATRIX_PATH.read_text(encoding="utf-8"))
    stats = collect_content()
    OUT_PATH.write_text(build(matrix, stats), encoding="utf-8")
    print("written", OUT_PATH)


if __name__ == "__main__":
    main()
