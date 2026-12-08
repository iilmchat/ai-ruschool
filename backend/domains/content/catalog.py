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
    ("geography", 5, "geo5-earth-universe", "base"): (1, "Земля во Вселенной"),
    ("geography", 5, "geo5-lithosphere", "base"): (2, "Литосфера"),
    ("geography", 5, "geo5-hydrosphere", "base"): (3, "Гидросфера"),
    ("geography", 5, "geo5-atmosphere-biosphere", "base"): (4, "Атмосфера и биосфера"),
    ("geography", 6, "geo6-shell", "base"): (1, "Географическая оболочка"),
    ("geography", 6, "geo6-zones", "base"): (2, "Природные зоны"),
    ("geography", 6, "geo6-population", "base"): (3, "Население"),
    ("geography", 6, "geo6-maps-regions", "base"): (4, "Карты и регионы"),
    ("geography", 7, "geo7-africa", "base"): (1, "Африка"),
    ("geography", 7, "geo7-australia-antarctica", "base"): (2, "Австралия и Антарктида"),
    ("geography", 7, "geo7-south-america", "base"): (3, "Южная Америка"),
    ("geography", 7, "geo7-north-america", "base"): (4, "Северная Америка"),
    ("geography", 7, "geo7-eurasia", "base"): (5, "Евразия"),
    ("geography", 8, "geo8-space", "base"): (1, "Пространство России"),
    ("geography", 8, "geo8-relief-climate", "base"): (2, "Рельеф и климат"),
    ("geography", 8, "geo8-waters-soils", "base"): (3, "Воды и почвы"),
    ("geography", 8, "geo8-zones", "base"): (4, "Природные зоны России"),
    ("geography", 8, "geo8-population", "base"): (5, "Население России"),
    ("geography", 9, "geo9-economy", "base"): (1, "Хозяйство России"),
    ("geography", 9, "geo9-regions", "base"): (2, "Регионы России"),
    ("geography", 9, "geo9-transport", "base"): (3, "Транспорт и связь"),
    ("geography", 9, "geo9-ecology", "base"): (4, "Экология и устойчивое развитие"),
    ("geography", 9, "geo9-project", "base"): (5, "Итоговый проект"),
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
    # 7 класс (M2/M3): доказательство, геометрия, функции, данные.
    ("math", 7, "proof-basics", "advanced"): (
        1,
        "Доказательство и равносильные преобразования",
    ),
    ("math", 7, "adv-7-geometry", "advanced"): (2, "Углублённая геометрия 7"),
    ("math", 7, "adv-7-functions", "advanced"): (3, "Функции и графики (углублённо)"),
    ("math", 7, "adv-7-data-project", "advanced"): (
        4,
        "Вероятность и статистика (углублённо)",
    ),
    # 1 класс (Петерсон, M6).
    ("math", 1, "adv-1-numbers", "advanced"): (1, "Числа и модели (углублённо)"),
    ("math", 1, "adv-1-arithmetic", "advanced"): (2, "Сложение и вычитание (углублённо)"),
    ("math", 1, "adv-1-geometry", "advanced"): (3, "Формы и пространство (углублённо)"),
    ("math", 1, "adv-1-logic-data", "advanced"): (4, "Логика и данные (углублённо)"),
    # 2 класс (Петерсон, M7).
    ("math", 2, "adv-2-numbers", "advanced"): (1, "Разряды и оценка (углублённо)"),
    ("math", 2, "adv-2-operations", "advanced"): (2, "Умножение и деление (углублённо)"),
    ("math", 2, "adv-2-geometry", "advanced"): (3, "Периметр и площадь (углублённо)"),
    ("math", 2, "adv-2-logic-data", "advanced"): (4, "Таблицы и закономерности (углублённо)"),
    # 3 класс (Петерсон, M8).
    ("math", 3, "adv-3-numbers", "advanced"): (1, "Многозначные числа (углублённо)"),
    ("math", 3, "adv-3-multiplication", "advanced"): (2, "Умножение (углублённо)"),
    ("math", 3, "adv-3-geometry", "advanced"): (3, "Площадь и разрезания (углублённо)"),
    ("math", 3, "adv-3-data", "advanced"): (4, "Данные и диаграммы (углублённо)"),
    # 4 класс (Петерсон, M9).
    ("math", 4, "adv-4-numbers", "advanced"): (1, "Дроби и координатный луч (углублённо)"),
    ("math", 4, "adv-4-fractions", "advanced"): (2, "Действия с дробями (углублённо)"),
    ("math", 4, "adv-4-geometry", "advanced"): (3, "Углы, площади, объём (углублённо)"),
    ("math", 4, "adv-4-data", "advanced"): (4, "Среднее и данные (углублённо)"),
    # 5 класс (Дорофеев/Петерсон, M10).
    ("math", 5, "adv-5-natural", "advanced"): (1, "Натуральные числа (углублённо)"),
    ("math", 5, "adv-5-fractions", "advanced"): (2, "Дроби и проценты (углублённо)"),
    ("math", 5, "adv-5-geometry", "advanced"): (3, "Площади и объёмы (углублённо)"),
    ("math", 5, "adv-5-data-project", "advanced"): (4, "Данные и проект (углублённо)"),
    # 6 класс (М11).
    ("math", 6, "adv-6-divisibility", "advanced"): (1, "Делимость и остатки (углублённо)"),
    ("math", 6, "adv-6-ratios", "advanced"): (2, "Отношения и пропорции (углублённо)"),
    ("math", 6, "adv-6-geometry", "advanced"): (3, "Геометрия 6 (углублённо)"),
    ("math", 6, "adv-6-data-project", "advanced"): (4, "Статистика и проект (углублённо)"),
    # 10 класс (профиль/Физтех, M12).
    ("math", 10, "adv-10-algebra", "advanced"): (1, "Алгебра 10 (углублённо)"),
    ("math", 10, "adv-10-analysis", "advanced"): (2, "Начала анализа 10 (углублённо)"),
    ("math", 10, "adv-10-geometry", "advanced"): (3, "Стереометрия 10 (углублённо)"),
    ("math", 10, "adv-10-probability", "advanced"): (4, "Вероятность 10 (углублённо)"),
    ("math", 10, "adv-10-project", "advanced"): (5, "Проект 10"),
    # 11 класс (M13).
    ("math", 11, "adv-11-algebra", "advanced"): (1, "Алгебра 11 (углублённо)"),
    ("math", 11, "adv-11-analysis", "advanced"): (2, "Интеграл и функции 11 (углублённо)"),
    ("math", 11, "adv-11-geometry", "advanced"): (3, "Тела вращения 11 (углублённо)"),
    ("math", 11, "adv-11-probability", "advanced"): (4, "Вероятность 11 (углублённо)"),
    ("math", 11, "adv-11-exam-project", "advanced"): (5, "Итоговый проект 11"),
    # 8 класс (технологический прорыв, M4).
    ("math", 8, "adv-8-algebra", "advanced"): (1, "Углублённая алгебра 8"),
    ("math", 8, "adv-8-geometry", "advanced"): (2, "Углублённая геометрия 8"),
    ("math", 8, "adv-8-functions", "advanced"): (3, "Функции и графики 8 (углублённо)"),
    ("math", 8, "adv-8-data-project", "advanced"): (4, "Вероятность и статистика 8 (углублённо)"),
    # 9 класс (M5).
    ("math", 9, "adv-9-algebra", "advanced"): (1, "Углублённая алгебра 9"),
    ("math", 9, "adv-9-geometry", "advanced"): (2, "Углублённая геометрия 9"),
    ("math", 9, "adv-9-functions", "advanced"): (3, "Функции и графики 9 (углублённо)"),
    ("math", 9, "adv-9-probability-project", "advanced"): (
        4,
        "Вероятность и комбинаторика (углублённо)",
    ),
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
