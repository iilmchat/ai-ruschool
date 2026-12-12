"""Pydantic-модели контент-схемы lesson.v1 (ADR-002, SPEC § 4).

Источник истины — ``content/schema/lesson.v1.schema.json``. Модели повторяют
все поля, перечисления и ограничения схемы; лишние поля запрещены.
Тест-синхронизация (``tests/test_schema_pydantic_sync.py``) сравнивает контракты
этого модуля с JSON Schema и падает при расхождении (KI-008).
"""

from typing import Annotated, Literal

from pydantic import BaseModel, ConfigDict, Field, StringConstraints, model_validator

Slug = Annotated[str, StringConstraints(pattern=r"^[a-z0-9]+(-[a-z0-9]+)*$")]
ExerciseId = Annotated[str, StringConstraints(pattern=r"^(ex|hw)-[0-9]{2,}$")]
Subject = Literal[
    "math",
    "russian",
    "literature",
    "geography",
    "informatics",
    "physics",
    "english",
    "spanish",
    "chinese",
    "french",
    "german",
]
BlockType = Literal["theory", "example", "note", "media", "figure"]
Difficulty = Literal["easy", "medium", "hard"]
Level = Literal["base", "advanced"]
Line = Literal[
    "moro",
    "peterson",
    "vilenkin",
    "dorofeev-peterson",
    "makarychev",
    "atanasyan",
    "vysotsky",
    "alimov",
    "kanakina",
    "ladyzhenskaya",
    "goltsova",
    "korovina",
    "lebedev",
    "techno-breakthrough",
    "vertical",
    "pratusevich",
    "fiztech",
    "mordkovich",
    "barkhudarov",
    "rybchenkova",
    "gusarova",
    "mikhailov",
    "alekseev",
    "lobzhanidze",
    "domogatskikh",
    "other",
]
ExerciseType = Literal[
    "single_choice",
    "multi_choice",
    "numeric_input",
    "fraction",
    "ordering",
    "matching",
    "text_input",
    "expression",
    "manual_review",
    "code",
]
CheckKind = Literal[
    "choice",
    "choice_set",
    "numeric",
    "fraction",
    "order",
    "matching",
    "text",
    "expression",
    "manual",
    "code",
]


class _StrictModel(BaseModel):
    """Базовая модель: лишние поля запрещены (additionalProperties=false)."""

    model_config = ConfigDict(extra="forbid")


class TextbookRef(_StrictModel):
    """Библиографическая ссылка на учебник (источник тем, не текст — KI-002).

    С 2026-12-01 (v1.1, additive) — поля line/level/edition/parts/sections:
    линия ФПУ, уровень, издание, части и разделы (см. docs/METHODOLOGY.md).
    """

    title: str
    authors: str | None = None
    publisher: str | None = None
    year: int | None = None
    edition: str | None = None
    parts: Annotated[int, Field(ge=1)] | None = None
    sections: list[str] = Field(default_factory=list)
    pages: str | None = None
    line: Line | None = None
    level: Level | None = None


class FigurePoint(_StrictModel):
    """Точка на фигуре (координатная плоскость, ломаная)."""

    x: float
    y: float
    label: str | None = None


class FigureBar(_StrictModel):
    """Столбец диаграммы/гистограммы."""

    label: str
    value: float


class FigureArc(_StrictModel):
    """Дуга окружности в градусах (0 ≤ startDeg < endDeg ≤ 360)."""

    startDeg: float = Field(ge=0, le=360)
    endDeg: float = Field(ge=0, le=360)


class Figure(_StrictModel):
    """Декларативная фигура урока (ADR-012): рендер в SVG на клиенте.

    `expr` вычисляется ограниченным парсером (без eval) — только для отображения.
    v1.3: `polygon` (vertices/labels/marks/closed) и `circle` (center/radius/arc).
    """

    kind: Literal[
        "function_plot",
        "coordinate_points",
        "number_line",
        "triangle",
        "angle",
        "parallel_lines",
        "bar_chart",
        "histogram",
        "polygon",
        "circle",
    ]
    expr: str | None = None
    domain: list[float] | None = None
    yDomain: list[float] | None = None
    grid: bool | None = None
    label: str | None = None
    points: list[FigurePoint] | None = None
    vertices: list[
        Annotated[list[float], Field(min_length=2, max_length=2)]
    ] | None = Field(default=None, min_length=3)
    center: list[float] | None = Field(
        default=None, min_length=2, max_length=2
    )
    radius: float | None = Field(default=None, gt=0)
    arc: FigureArc | None = None
    closed: bool | None = None
    labels: list[str] | None = None
    marks: list[str] | None = None
    data: list[FigureBar] | None = None
    alt: str | None = None
    desc: str | None = None


class Block(_StrictModel):
    """Блок теории, примера, заметки, медиа или фигуры в теле урока."""

    type: BlockType
    content: str
    mediaUrl: str | None = None
    figure: Figure | None = None


class Pair(_StrictModel):
    """Пара задания на сопоставление: левая и правая части."""

    left: str
    right: str


class CodeTest(_StrictModel):
    """Один stdout-тест code-задания (S-26)."""

    stdin: Annotated[str, StringConstraints(max_length=2000)] | None = None
    expectedStdout: Annotated[
        str, StringConstraints(max_length=2000)
    ]


class CheckSpec(_StrictModel):
    """Спецификация проверки задания для детерминированного engine (ADR-003)."""

    kind: CheckKind
    correctIndex: int | None = Field(default=None, ge=0)
    correctIndexes: list[Annotated[int, Field(ge=0)]] | None = None
    value: float | str | None = None
    tolerance: float | None = Field(default=None, ge=0)
    numerator: int | None = None
    denominator: int | None = Field(default=None, ge=1)
    requireSimplified: bool | None = None
    correctOrder: list[str] | None = None
    correctPairs: list[Annotated[list[str], Field(min_length=2, max_length=2)]] | None = None
    accepted: list[str] | None = None
    normalize: str | None = None
    equivalentTo: str | None = None
    variables: list[str] | None = None
    language: Literal["python"] | None = None
    tests: list[CodeTest] | None = Field(
        default=None, min_length=1, max_length=5
    )
    timeoutS: float | None = Field(default=None, ge=1, le=5)

    @model_validator(mode="after")
    def _validate_code(self) -> "CheckSpec":
        """code-поля обязательны только для kind=code (S-26)."""
        if self.kind == "code":
            if self.language != "python":
                raise ValueError("code: language должен быть python")
            if not self.tests:
                raise ValueError("code: нужен 1–5 тестов")
        elif (
            self.language is not None
            or self.tests is not None
            or self.timeoutS is not None
        ):
            raise ValueError("code-поля допустимы только для kind=code")
        return self


class Exercise(_StrictModel):
    """Задание урока или домашней работы с чек-спецификацией."""

    id: ExerciseId
    type: ExerciseType
    prompt: Annotated[str, StringConstraints(min_length=1)]
    check: CheckSpec
    points: int = Field(default=1, ge=1)
    difficulty: Difficulty = "easy"
    hints: list[str] = Field(default_factory=list)
    solutionSteps: list[str] = Field(default_factory=list)
    options: list[str] | None = None
    items: list[str] | None = None
    pairs: list[Pair] | None = None


class PlannedResults(_StrictModel):
    """Планируемые результаты ФРП: личностные, метапредметные, предметные."""

    personal: list[str] = Field(default_factory=list)
    meta: list[str] = Field(default_factory=list)
    subject: list[str] = Field(default_factory=list)


class ProgramRef(_StrictModel):
    """Привязка урока к ФООП/ФРП: раздел, тема, часы, планируемые результаты.

    Поля ``foop``/``frp`` — названия документов; ``section`` — раздел ФРП
    (основной локатор, как ``textbookRefs[].sections`` для учебника);
    ``hours`` — часы раздела по тематическому планированию ФРП.
    """

    foop: str | None = None
    frp: str
    section: str
    topic: str | None = None
    hours: Annotated[int, Field(ge=1)] | None = None
    plannedResults: PlannedResults | None = None


class Lesson(_StrictModel):
    """Урок lesson.v1: метаданные, блоки, классные и домашние задания."""

    schemaVersion: Literal[1]
    id: Slug
    subject: Subject
    grade: Annotated[int, Field(ge=1, le=11)]
    level: Level = "base"
    unit: Slug
    title: Annotated[str, StringConstraints(min_length=1)]
    blocks: list[Block]
    exercises: list[Exercise] = Field(min_length=1)
    objectives: list[str] = Field(default_factory=list)
    textbookRefs: list[TextbookRef] = Field(default_factory=list)
    programRefs: list[ProgramRef] = Field(default_factory=list)
    estimatedMinutes: int | None = Field(default=None, ge=1)
    homework: list[Exercise] = Field(default_factory=list)


