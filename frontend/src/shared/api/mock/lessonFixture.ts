import rawLesson from "../../../../../content/math/grade-01/unit-01/lesson-01.json";
import type {
  Difficulty,
  ExerciseType,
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
  blocks: Array<{ type: string; content: string; mediaUrl?: string }>;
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

function toPublicExercise(exercise: RawExercise): LessonExercise {
  return {
    id: exercise.id,
    type: exercise.type as ExerciseType,
    prompt: exercise.prompt,
    points: exercise.points ?? 1,
    difficulty: (exercise.difficulty ?? "easy") as Difficulty,
    hints: exercise.hints ?? [],
    ...(exercise.options ? { options: exercise.options } : {}),
    ...(exercise.items ? { items: exercise.items } : {}),
    ...(exercise.pairs ? { pairs: exercise.pairs } : {}),
  };
}

function toPublicBlocks(): LessonBlock[] {
  return source.blocks.map((block) => ({
    type: isBlockType(block.type) ? block.type : "note",
    content: block.content,
    mediaUrl: block.mediaUrl ?? null,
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
    blocks: toPublicBlocks(),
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

export function mockSolutionSteps(exerciseId: string): string[] {
  return findMockExercise(exerciseId)?.solutionSteps ?? [];
}
