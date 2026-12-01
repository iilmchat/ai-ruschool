"""Каталог курсов/юнитов: детерминированные id, порядок и названия (S-05).

Источник канонических slug'ов юнитов — CONTENT_MODEL § 5 (S-10). Импорт
контента и миграция ``s05_catalog_attempts`` используют одни и те же UUID,
поэтому строки курсов/юнитов идемпотентны и не зависят от порядка файлов.
"""

import uuid
from typing import Final

#: Русские названия предметов для заголовков курсов.
SUBJECT_TITLES: Final[dict[str, str]] = {
    "math": "Математика",
    "russian": "Русский язык",
    "literature": "Литература",
    "geography": "География",
    "informatics": "Информатика",
    "physics": "Физика",
    "english": "Английский язык",
    "spanish": "Испанский язык",
    "chinese": "Китайский язык",
    "french": "Французский язык",
    "german": "Немецкий язык",
}

#: Канонические юниты математики 1 класса: (порядок, название).
CANONICAL_UNITS: Final[dict[tuple[str, int, str], tuple[int, str]]] = {
    ("math", 1, "numbers-1-10"): (1, "Числа от 1 до 10"),
    ("math", 1, "numbers-11-20"): (2, "Числа от 11 до 20"),
    ("math", 1, "addition-subtraction-20"): (3, "Сложение и вычитание в пределах 20"),
    ("math", 1, "measurements"): (4, "Величины"),
}

#: Версия курса по умолчанию (контент lesson.v1 пока единственная).
COURSE_VERSION: Final[str] = "1.0"


def course_row_id(subject: str, grade: int) -> uuid.UUID:
    """Детерминированный UUID курса (предмет × класс)."""
    return uuid.uuid5(uuid.NAMESPACE_URL, f"course:{subject}:{grade}")


def unit_row_id(subject: str, grade: int, unit: str) -> uuid.UUID:
    """Детерминированный UUID юнита (совместим с импортом S-02)."""
    return uuid.uuid5(uuid.NAMESPACE_URL, f"unit:{subject}:{grade}:{unit}")


def course_title(subject: str, grade: int) -> str:
    """Заголовок курса: «Математика, 1 класс»."""
    return f"{SUBJECT_TITLES.get(subject, subject)}, {grade} класс"


def unit_title(subject: str, grade: int, unit: str) -> str:
    """Название юнита; для неизвестных — читаемый slug."""
    canonical = CANONICAL_UNITS.get((subject, grade, unit))
    if canonical is not None:
        return canonical[1]
    return unit.replace("-", " ").strip().capitalize() or unit


def unit_order(subject: str, grade: int, unit: str, fallback: int) -> int:
    """Порядок юнита: канонический или переданный fallback (100+)."""
    canonical = CANONICAL_UNITS.get((subject, grade, unit))
    if canonical is not None:
        return canonical[0]
    return fallback
