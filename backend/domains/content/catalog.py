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
    # --- Математика, база 2–11 (ru-названия вместо slug-фолбэка) ---
    ("math", 2, "numbers-to-100", "base"): (1, "Числа от 1 до 100"),
    ("math", 2, "addition-subtraction-100", "base"): (
        2,
        "Сложение и вычитание в пределах 100",
    ),
    ("math", 2, "multiplication-division", "base"): (3, "Умножение и деление"),
    ("math", 2, "measurements-geometry", "base"): (4, "Величины и геометрия"),
    ("math", 3, "numbers-100-review", "base"): (1, "Повторение: числа до 100"),
    ("math", 3, "table-multiplication", "base"): (2, "Табличное умножение и деление"),
    ("math", 3, "off-table-multiplication", "base"): (
        3,
        "Внетабличное умножение и деление",
    ),
    ("math", 3, "numbers-to-1000", "base"): (4, "Числа от 1 до 1000"),
    ("math", 4, "numbers-1000-review", "base"): (1, "Повторение: числа до 1000"),
    ("math", 4, "multiply-divide-single-digit", "base"): (
        2,
        "Умножение и деление на однозначное число",
    ),
    ("math", 4, "numbers-above-1000", "base"): (3, "Многозначные числа"),
    ("math", 4, "quantities-geometry-4", "base"): (4, "Величины и геометрия"),
    ("math", 5, "natural-numbers", "base"): (1, "Натуральные числа"),
    ("math", 5, "addition-subtraction-natural", "base"): (
        2,
        "Сложение и вычитание натуральных чисел",
    ),
    ("math", 5, "multiplication-division-natural", "base"): (
        3,
        "Умножение и деление натуральных чисел",
    ),
    ("math", 5, "fractions", "base"): (4, "Обыкновенные дроби"),
    ("math", 6, "divisibility", "base"): (1, "Делимость чисел"),
    ("math", 6, "fractions-6", "base"): (2, "Дроби с разными знаменателями"),
    ("math", 6, "fraction-operations", "base"): (3, "Умножение и деление дробей"),
    ("math", 6, "ratios-proportions", "base"): (4, "Отношения и пропорции"),
    ("math", 7, "expressions", "base"): (1, "Выражения и преобразования"),
    ("math", 7, "equations", "base"): (2, "Уравнения"),
    ("math", 7, "linear-function", "base"): (3, "Линейная функция"),
    ("math", 7, "powers", "base"): (4, "Степени и одночлены"),
    ("math", 7, "polynomials", "base"): (5, "Многочлены"),
    ("math", 7, "multiplication-formulas", "base"): (
        6,
        "Формулы сокращённого умножения",
    ),
    ("math", 7, "linear-systems", "base"): (7, "Системы линейных уравнений"),
    ("math", 7, "review-7", "base"): (8, "Повторение за 7 класс"),
    ("math", 7, "initial-geometry", "base"): (9, "Начальная геометрия"),
    ("math", 7, "triangles", "base"): (10, "Треугольники"),
    ("math", 7, "parallel-lines", "base"): (11, "Параллельные прямые"),
    ("math", 7, "triangle-relations", "base"): (12, "Соотношения в треугольнике"),
    ("math", 7, "constructions", "base"): (13, "Геометрические построения"),
    ("math", 7, "descriptive-statistics", "base"): (14, "Описательная статистика"),
    ("math", 7, "random-variability", "base"): (15, "Случайная изменчивость"),
    ("math", 7, "probability", "base"): (16, "Вероятность"),
    ("math", 8, "rational-fractions", "base"): (1, "Рациональные дроби"),
    ("math", 8, "square-roots", "base"): (2, "Квадратные корни"),
    ("math", 8, "quadratic-equations", "base"): (3, "Квадратные уравнения"),
    ("math", 8, "quadrilaterals", "base"): (4, "Четырёхугольники"),
    ("math", 8, "areas", "base"): (5, "Площади"),
    ("math", 8, "similar-triangles", "base"): (6, "Подобие треугольников"),
    ("math", 8, "statistics-8", "base"): (7, "Статистика"),
    ("math", 8, "probability-8", "base"): (8, "Вероятность"),
    ("math", 8, "circle", "base"): (9, "Окружность"),
    ("math", 9, "quadratic-function", "base"): (1, "Квадратичная функция"),
    ("math", 9, "equations-inequalities", "base"): (2, "Уравнения и неравенства"),
    ("math", 9, "systems-equations", "base"): (3, "Системы уравнений"),
    ("math", 9, "progressions", "base"): (4, "Прогрессии"),
    ("math", 9, "vectors", "base"): (5, "Векторы"),
    ("math", 9, "coordinate-method", "base"): (6, "Метод координат"),
    ("math", 9, "sine-cosine-rules", "base"): (7, "Синусы и косинусы"),
    ("math", 9, "statistics-9", "base"): (8, "Статистика"),
    ("math", 9, "probability-9", "base"): (9, "Вероятность"),
    ("math", 10, "trigonometry", "base"): (1, "Тригонометрия"),
    ("math", 10, "derivative", "base"): (2, "Производная"),
    ("math", 10, "functions-10", "base"): (3, "Функции и графики"),
    ("math", 10, "parallel-perpendicular", "base"): (
        4,
        "Параллельность и перпендикулярность",
    ),
    ("math", 10, "polyhedra", "base"): (5, "Многогранники"),
    ("math", 10, "vectors-space", "base"): (6, "Векторы в пространстве"),
    ("math", 10, "statistics-10", "base"): (7, "Статистика"),
    ("math", 10, "probability-10", "base"): (8, "Вероятность"),
    ("math", 11, "exponential-logarithmic", "base"): (
        1,
        "Показательная и логарифмическая функции",
    ),
    ("math", 11, "integral", "base"): (2, "Интеграл"),
    ("math", 11, "equations-inequalities-11", "base"): (
        3,
        "Уравнения и неравенства",
    ),
    ("math", 11, "solids-revolution", "base"): (4, "Тела вращения"),
    ("math", 11, "volumes", "base"): (5, "Объёмы"),
    ("math", 11, "coordinate-space", "base"): (6, "Координаты в пространстве"),
    ("math", 11, "statistics-11", "base"): (7, "Статистика"),
    ("math", 11, "probability-11", "base"): (8, "Вероятность"),
    # --- Русский язык 1–11 ---
    ("russian", 1, "sounds-letters", "base"): (1, "Звуки и буквы"),
    ("russian", 1, "word-sentence", "base"): (2, "Слово и предложение"),
    ("russian", 2, "sounds-letters-2", "base"): (1, "Звуки и буквы. Алфавит"),
    ("russian", 2, "spelling-basics", "base"): (2, "Основы правописания"),
    ("russian", 2, "sentence-punctuation", "base"): (
        3,
        "Предложение и знаки препинания",
    ),
    ("russian", 3, "word-structure", "base"): (1, "Состав слова"),
    ("russian", 3, "parts-of-speech", "base"): (2, "Части речи"),
    ("russian", 3, "spelling-3", "base"): (3, "Правописание"),
    ("russian", 3, "punctuation-3", "base"): (4, "Пунктуация"),
    ("russian", 4, "word-structure-4", "base"): (1, "Состав слова"),
    ("russian", 4, "parts-of-speech-4", "base"): (2, "Части речи"),
    ("russian", 4, "spelling-4", "base"): (3, "Правописание"),
    ("russian", 4, "speech-development", "base"): (4, "Развитие речи"),
    ("russian", 5, "syntax-5", "base"): (1, "Синтаксис"),
    ("russian", 5, "phonetics-lexis-5", "base"): (2, "Фонетика и лексика"),
    ("russian", 5, "morphology-5", "base"): (3, "Морфология"),
    ("russian", 6, "morphemics-6", "base"): (1, "Морфемика"),
    ("russian", 6, "morphology-6", "base"): (2, "Морфология"),
    ("russian", 6, "syntax-6", "base"): (3, "Синтаксис"),
    ("russian", 7, "morphology-7", "base"): (1, "Морфология"),
    ("russian", 7, "syntax-7", "base"): (2, "Синтаксис"),
    ("russian", 7, "spelling-7", "base"): (3, "Правописание"),
    ("russian", 8, "syntax-8", "base"): (1, "Синтаксис"),
    ("russian", 8, "punctuation-8", "base"): (2, "Пунктуация"),
    ("russian", 8, "spelling-8", "base"): (3, "Правописание"),
    ("russian", 9, "syntax-9", "base"): (1, "Синтаксис"),
    ("russian", 9, "punctuation-9", "base"): (2, "Пунктуация"),
    ("russian", 9, "spelling-9", "base"): (3, "Правописание"),
    ("russian", 9, "speech-9", "base"): (4, "Развитие речи"),
    ("russian", 10, "lexis-stylistics", "base"): (1, "Лексика и стилистика"),
    ("russian", 10, "morphology-spelling-10", "base"): (
        2,
        "Морфология и правописание",
    ),
    ("russian", 10, "syntax-punctuation-10", "base"): (
        3,
        "Синтаксис и пунктуация",
    ),
    ("russian", 10, "speech-10", "base"): (4, "Развитие речи"),
    ("russian", 11, "syntax-punctuation-11", "base"): (
        1,
        "Синтаксис и пунктуация",
    ),
    ("russian", 11, "spelling-11", "base"): (2, "Правописание"),
    ("russian", 11, "stylistics-11", "base"): (3, "Стилистика"),
    ("russian", 11, "speech-11", "base"): (4, "Развитие речи"),
    # --- Литература 5–11 ---
    ("literature", 5, "folklore", "base"): (1, "Фольклор"),
    ("literature", 5, "literary-tale", "base"): (2, "Литературная сказка"),
    ("literature", 5, "nature-lyrics", "base"): (3, "Лирика о природе"),
    ("literature", 6, "myths-heroes", "base"): (1, "Мифы и былины"),
    ("literature", 6, "prose-6", "base"): (2, "Проза"),
    ("literature", 6, "lyrics-6", "base"): (3, "Лирика"),
    ("literature", 7, "heroic-epic", "base"): (1, "Героический эпос"),
    ("literature", 7, "prose-7", "base"): (2, "Проза"),
    ("literature", 7, "lyrics-7", "base"): (3, "Лирика"),
    ("literature", 8, "classicism-romanticism", "base"): (
        1,
        "Классицизм и романтизм",
    ),
    ("literature", 8, "prose-8", "base"): (2, "Проза"),
    ("literature", 8, "lyrics-8", "base"): (3, "Лирика"),
    ("literature", 9, "golden-age", "base"): (1, "Золотой век"),
    ("literature", 9, "prose-9", "base"): (2, "Проза"),
    ("literature", 9, "lyrics-9", "base"): (3, "Лирика"),
    ("literature", 10, "russian-classics-19", "base"): (
        1,
        "Русская классика 19 века",
    ),
    ("literature", 10, "prose-10", "base"): (2, "Проза"),
    ("literature", 10, "lyrics-10", "base"): (3, "Лирика"),
    ("literature", 11, "silver-age", "base"): (1, "Серебряный век"),
    ("literature", 11, "prose-11", "base"): (2, "Проза"),
    ("literature", 11, "lyrics-11", "base"): (3, "Лирика"),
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
