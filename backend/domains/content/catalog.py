"""Каталог курсов/юнитов: уровни base/advanced и детерминированные id (S-05/S-22a).

Базовые id не меняются (ADR-015): для ``level="base"`` UUID курса/юнита
совпадают с прежними. Для advanced в ключ uuid5 добавляется уровень.
Канонические юниты заданы отдельно для base и advanced (advanced дополняется
контентом; пустой словарь = fallback по slug).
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

#: Канонические юниты base: (subject, grade, unit, level) → (порядок, название).
CANONICAL_UNITS: Final[dict[tuple[str, int, str, str], tuple[int, str]]] = {
    ("math", 1, "numbers-1-10", "base"): (1, "Числа от 1 до 10"),
    ("math", 1, "numbers-11-20", "base"): (2, "Числа от 11 до 20"),
    ("math", 1, "addition-subtraction-20", "base"): (
        3,
        "Сложение и вычитание в пределах 20",
    ),
    ("math", 1, "measurements", "base"): (4, "Величины"),
}

#: Канонические юниты advanced (пока пусто; заполняется контентом S-22+).
ADVANCED_CANONICAL_UNITS: Final[
    dict[tuple[str, int, str, str], tuple[int, str]]
] = {
    # Пилот M2 (углублённая алгебра 7): доказательство и равносильные преобразования.
    ("math", 7, "proof-basics", "advanced"): (
        1,
        "Доказательство и равносильные преобразования",
    ),
    # M3: углублённая геометрия 7 (по плану M1 § 3.3).
    ("math", 7, "adv-7-geometry", "advanced"): (2, "Углублённая геометрия 7"),
    # Следующие юниты 7 класса (план M1): функции и данные.
    ("math", 7, "adv-7-functions", "advanced"): (3, "Функции и графики (углублённо)"),
    ("math", 7, "adv-7-data-project", "advanced"): (4, "Вероятность и статистика (углублённо)"),
}

#: Версия курса по умолчанию (контент lesson.v1 пока единственная).
COURSE_VERSION: Final[str] = "1.0"

LEVELS: Final[frozenset[str]] = frozenset({"base", "advanced"})


def _normalize_level(level: str) -> str:
    if level not in LEVELS:
        raise ValueError(f"Недопустимый уровень курса: {level!r}")
    return level


def course_row_id(subject: str, grade: int, level: str = "base") -> uuid.UUID:
    """Детерминированный UUID курса; для base — прежний id (ADR-015)."""
    clean_level = _normalize_level(level)
    if clean_level == "base":
        return uuid.uuid5(uuid.NAMESPACE_URL, f"course:{subject}:{grade}")
    return uuid.uuid5(
        uuid.NAMESPACE_URL, f"course:{subject}:{grade}:{clean_level}"
    )


def unit_row_id(
    subject: str, grade: int, unit: str, level: str = "base"
) -> uuid.UUID:
    """Детерминированный UUID юнита; для base — прежний id."""
    clean_level = _normalize_level(level)
    if clean_level == "base":
        return uuid.uuid5(uuid.NAMESPACE_URL, f"unit:{subject}:{grade}:{unit}")
    return uuid.uuid5(
        uuid.NAMESPACE_URL,
        f"unit:{subject}:{grade}:{clean_level}:{unit}",
    )


def course_title(subject: str, grade: int, level: str = "base") -> str:
    """Заголовок курса: «Математика, 1 класс» / «… (углублённый)»."""
    clean_level = _normalize_level(level)
    title = f"{SUBJECT_TITLES.get(subject, subject)}, {grade} класс"
    return f"{title} (углублённый)" if clean_level == "advanced" else title


def _unit_map(level: str) -> dict[tuple[str, int, str, str], tuple[int, str]]:
    return (
        ADVANCED_CANONICAL_UNITS if level == "advanced" else CANONICAL_UNITS
    )


def unit_title(
    subject: str, grade: int, unit: str, level: str = "base"
) -> str:
    """Название юнита; для неизвестных — читаемый slug."""
    canonical = _unit_map(_normalize_level(level)).get(
        (subject, grade, unit, level)
    )
    if canonical is not None:
        return canonical[1]
    return unit.replace("-", " ").strip().capitalize() or unit


def unit_order(
    subject: str, grade: int, unit: str, fallback: int, level: str = "base"
) -> int:
    """Порядок юнита: канонический или переданный fallback (100+)."""
    canonical = _unit_map(_normalize_level(level)).get(
        (subject, grade, unit, level)
    )
    if canonical is not None:
        return canonical[0]
    return fallback
