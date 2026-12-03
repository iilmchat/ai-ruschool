import rawLesson from "../../../../../content/math/grade-01/unit-01/lesson-01.json";
import type {
  Difficulty,
  ExerciseType,
  FigureSpec,
  LessonBlock,
  LessonBlockType,
  LessonDetail,
  LessonExercise,
} from "../lessonTypes";

/**
 * Мок-фикстура урока: эталонный `content/math/grade-01/unit-01/lesson-01.json`
 * импортируется только на чтение (RULES: content — зона контент-агента).
 *
 * Правильные ответы (`check`) и `solutionSteps` остаются в мок-«сервере»;
 * в публичный DTO они не попадают. Дополнительно к пяти упражнениям урока
 * добавлена ручная работа `hw-04` как `ex-06`, чтобы плеер проверил все типы
 * S-08 на одной фикстуре (см. отчёт S-08 § 5).
 */

export interface RawCheck {
  kind: string;
  correctIndex?: number;
  correctIndexes?: number[];
  value?: number | string;
  tolerance?: number;
  correctOrder?: string[];
  correctPairs?: Array<[string, string]>;
}

export interface RawExercise {
  id: string;
  type: string;
  prompt: string;
  options?: string[];
  items?: string[];
  pairs?: Array<{ left: string; right: string }>;
  check: RawCheck;
  points?: number;
  difficulty?: string;
  hints?: string[];
  solutionSteps?: string[];
}

interface RawLesson {
  id: string;
  subject: string;
  grade: number;
  unit: string;
  title: string;
  objectives: string[];
  estimatedMinutes: number;
  blocks: Array<{ type: string; content: string; mediaUrl?: string; figure?: FigureSpec }>;
  exercises: RawExercise[];
  homework: RawExercise[];
}

const source = rawLesson as unknown as RawLesson;

export const MOCK_LESSON_ID = source.id;

const SUPPORTED_TYPES: readonly ExerciseType[] = [
  "single_choice",
  "multi_choice",
  "numeric_input",
  "ordering",
  "matching",
  "manual_review",
];

const BLOCK_TYPES: readonly LessonBlockType[] = ["theory", "example", "note", "media"];

function isExerciseType(value: string): value is ExerciseType {
  return (SUPPORTED_TYPES as readonly string[]).includes(value);
}

function isBlockType(value: string): value is LessonBlockType {
  return (BLOCK_TYPES as readonly string[]).includes(value);
}

function manualDemo(): RawExercise | null {
  const homework = source.homework.find((exercise) => exercise.type === "manual_review");
  return homework ? { ...homework, id: "ex-06" } : null;
}

/** Все упражнения мок-урока, включая добавленную ручную работу. */
const manualExercise = manualDemo();
const allExercises: RawExercise[] = [
  ...source.exercises,
  ...(manualExercise ? [manualExercise] : []),
];

const FORMULA_OVERRIDES: Record<
  string,
  { prompt?: string; options?: string[]; hints?: string[] }
> = {
  "ex-01": {
    prompt: "Сколько будет $3 + 4$?",
    options: ["$5$", "$6$", "$7$", "$8$"],
    hints: ["Начни с $3$ и посчитай ещё $4$: $4, 5, 6, \\ldots$"],
  },
  "ex-02": {
    prompt: "Вычисли: $7 - 2 = ?$",
    hints: ["Было $7$, убрали $2$. Посчитай, сколько осталось."],
  },
};

/** Мок-фигуры v1.2: график, треугольник и диаграмма (content/ не меняем). */
const MOCK_MATH_NOTE: LessonBlock = {
  type: "note",
  content: "Проверь себя: $$\\frac{1}{2} + \\frac{1}{3} = \\frac{5}{6}$$",
};

const MOCK_FIGURE_BLOCKS: LessonBlock[] = [
  {
    type: "figure",
    content: "График функции $y = 2x + 1$.",
    figure: {
      kind: "function_plot",
      expr: "2*x+1",
      domain: [-3, 3],
      yDomain: [-5, 7],
      grid: true,
      label: "y = 2x + 1",
      alt: "Прямая y = 2x + 1 возрастает и проходит через точку 1 на оси y.",
      desc: "График линейной функции y = 2x + 1 на отрезке от минус трёх до трёх.",
      points: [{ x: 0, y: 1, label: "1" }],
    },
  },
  {
    type: "figure",
    content: "Прямоугольный треугольник $ABC$.",
    figure: {
      kind: "triangle",
      vertices: [
        [0, 0],
        [4, 0],
        [0, 3],
      ],
      labels: ["A", "B", "C"],
      marks: ["right_angle:A", "equal:1:AB,AC"],
      grid: false,
      alt: "Прямоугольный треугольник ABC с прямым углом A; стороны AB и AC отмечены засечками.",
      desc: "Треугольник с вершинами A, B, C; прямой угол при вершине A, равные отрезки AB и AC.",
    },
  },
  {
    type: "figure",
    content: "Прямой угол $AOB$.",
    figure: {
      kind: "angle",
      vertices: [
        [0, 0],
        [2, 0],
        [2, 2],
      ],
      labels: ["A", "O", "B"],
      marks: ["right_angle"],
      grid: false,
      alt: "Прямой угол AOB с вершиной O и квадратом прямого угла.",
      desc: "Угол AOB; лучи OA и OB образуют прямой угол.",
    },
  },
  {
    type: "figure",
    content: "Четырёхугольник $ABCD$.",
    figure: {
      kind: "polygon",
      vertices: [
        [0, 0],
        [4, 0],
        [4, 3],
        [0, 3],
      ],
      labels: ["A", "B", "C", "D"],
      marks: ["right_angle:A", "equal:1:AB,CD"],
      closed: true,
      alt: "Четырёхугольник ABCD с прямым углом A и равными сторонами AB и CD.",
      desc: "Замкнутый четырёхугольник ABCD; отмечены прямой угол A и равенство сторон AB и CD.",
    },
  },
  {
    type: "figure",
    content: "Окружность с центром $O$.",
    figure: {
      kind: "circle",
      center: [0, 0],
      radius: 3,
      points: [
        { x: 3, y: 0, label: "A" },
        { x: 0, y: 3, label: "B" },
      ],
      arc: { startDeg: 0, endDeg: 90 },
      labels: ["O"],
      alt: "Окружность с центром O, радиусом 3, точками A и B и дугой AB.",
      desc: "Окружность радиуса 3; центр O, точки A и B, дуга от A к B против часовой стрелки.",
    },
  },
  {
    type: "figure",
    content: "Сколько уроков посетили за неделю.",
    figure: {
      kind: "bar_chart",
      data: [
        { label: "Пн", value: 3 },
        { label: "Вт", value: 5 },
        { label: "Ср", value: 4 },
        { label: "Чт", value: 2 },
        { label: "Пт", value: 6 },
      ],
      grid: false,
      label: "Уроки за неделю",
      alt: "Столбчатая диаграмма посещённых уроков: в пятницу больше всего — шесть.",
      desc: "Диаграмма по дням недели: понедельник 3, вторник 5, среда 4, четверг 2, пятница 6.",
    },
  },
];

function toPublicExercise(exercise: RawExercise): LessonExercise {
  const formula = FORMULA_OVERRIDES[exercise.id];
  return {
    id: exercise.id,
    type: exercise.type as ExerciseType,
    prompt: formula?.prompt ?? exercise.prompt,
    points: exercise.points ?? 1,
    difficulty: (exercise.difficulty ?? "easy") as Difficulty,
    hints: formula?.hints ?? exercise.hints ?? [],
    ...(formula?.options ?? exercise.options ? { options: formula?.options ?? exercise.options } : {}),
    ...(exercise.items ? { items: exercise.items } : {}),
    ...(exercise.pairs ? { pairs: exercise.pairs } : {}),
  };
}

function toPublicBlocks(): LessonBlock[] {
  return source.blocks.map((block) => ({
    type: isBlockType(block.type) ? block.type : "note",
    content: block.content,
    mediaUrl: block.mediaUrl ?? null,
    ...(block.figure ? { figure: block.figure } : {}),
  }));
}

function toPublicExercises(exercises: RawExercise[]): LessonExercise[] {
  return exercises
    .filter((exercise) => isExerciseType(exercise.type))
    .map(toPublicExercise);
}

/** Публичный DTO урока без правильных ответов. */
export function buildMockLesson(): LessonDetail {
  return {
    id: source.id,
    subject: source.subject,
    grade: source.grade,
    unit: source.unit,
    title: source.title,
    objectives: source.objectives,
    estimatedMinutes: source.estimatedMinutes,
    blocks: [...toPublicBlocks(), MOCK_MATH_NOTE, ...MOCK_FIGURE_BLOCKS],
    exercises: toPublicExercises(allExercises.filter((item) => item.id !== "hw-04")),
    homework: toPublicExercises(source.homework),
  };
}

export function findMockExercise(exerciseId: string): RawExercise | null {
  return (
    allExercises.find((exercise) => exercise.id === exerciseId) ??
    source.homework.find((exercise) => exercise.id === exerciseId) ??
    null
  );
}

const SOLUTION_FORMULAS: Record<string, string[]> = {
  "ex-01": ["$3 + 4$: считаем от $3$ ещё четыре — $4, 5, 6, 7$.", "Ответ: $7$."],
  "ex-02": ["$7 - 2$: от $7$ считаем назад два — $6, 5$.", "Ответ: $5$."],
  "hw-01": ["$9 - 3 = 6$."],
  "hw-02": ["После $7$ идёт $8$."],
  "hw-03": ["$4 + 5 = 9$, значит пропущено $5$."],
  "hw-04": ["$5 + 3 = 8$ кружков."],
};

export function mockSolutionSteps(exerciseId: string): string[] {
  return SOLUTION_FORMULAS[exerciseId] ?? findMockExercise(exerciseId)?.solutionSteps ?? [];
}
