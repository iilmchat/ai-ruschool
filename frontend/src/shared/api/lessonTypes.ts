/** DTO плеера урока: контент lesson.v1, проверка ответа и попытки (SPEC § 2–3). */

export type LessonBlockType = "theory" | "example" | "note" | "media" | "figure";

/** Виды фигур lesson.v1: 8 базовых + polygon/circle (S-16i, аддитивно). */
export type FigureKind =
  | "function_plot"
  | "coordinate_points"
  | "number_line"
  | "triangle"
  | "angle"
  | "parallel_lines"
  | "bar_chart"
  | "histogram"
  | "polygon"
  | "circle";

export interface FigurePoint {
  x: number;
  /** Для number_line достаточно x; для плоскости — y. */
  y?: number;
  label?: string;
}

export interface FigureDatum {
  label: string;
  value: number;
}

export interface FigureArc {
  startDeg: number;
  endDeg: number;
}

/** Спецификация фигуры из `figure`-блока lesson.v1 v1.2 (S-16i: polygon/circle). */
export interface FigureSpec {
  kind: FigureKind;
  expr?: string;
  domain?: number[];
  yDomain?: number[];
  grid?: boolean;
  label?: string;
  points?: FigurePoint[];
  vertices?: number[][];
  labels?: string[];
  marks?: string[];
  data?: FigureDatum[];
  /** polygon: замкнутый контур (по умолчанию true). */
  closed?: boolean;
  /** circle: центр [x, y] и радиус. */
  center?: number[];
  radius?: number;
  /** circle: дуга от startDeg к endDeg (против часовой, см. FigureBlock). */
  arc?: FigureArc;
  alt?: string;
  desc?: string;
}

/** Блок теории/примера/заметки, медиа или фигуры. */
export interface LessonBlock {
  type: LessonBlockType;
  /** Markdown-текст блока (может содержать `$...$`/`$$...$$`). */
  content: string;
  /** Ссылка на медиа; пока контент не опубликован — null. */
  mediaUrl?: string | null;
  /** Данные фигуры для type="figure". */
  figure?: FigureSpec;
}

/** Типы заданий, которые умеет показывать плеер. */
export type ExerciseType =
  | "single_choice"
  | "multi_choice"
  | "numeric_input"
  | "text_input"
  | "expression"
  | "fraction"
  | "ordering"
  | "matching"
  | "manual_review";

export type Difficulty = "easy" | "medium" | "hard";

export interface MatchPairOption {
  left: string;
  right: string;
}

/**
 * Публичное задание из `GET /lessons/{id}`: без `check` и `solutionSteps`,
 * чтобы правильный ответ не попадал в браузер ученика.
 */
export interface LessonExercise {
  id: string;
  type: ExerciseType;
  prompt: string;
  points: number;
  difficulty: Difficulty;
  /** Лестница подсказок: выдаются по одной. */
  hints: string[];
  options?: string[];
  items?: string[];
  pairs?: MatchPairOption[];
}

export interface LessonDetail {
  id: string;
  subject: string;
  grade: number;
  unit: string;
  title: string;
  objectives: string[];
  estimatedMinutes: number;
  blocks: LessonBlock[];
  /** Классные задания (kind=classwork, свободная практика). */
  exercises: LessonExercise[];
  /** Домашние задания (kind=homework), включая manual_review. */
  homework: LessonExercise[];
}

/** Ответ реального `GET /lessons/{id}` (S-05): контент вложен в `content`. */
export interface LessonResponse {
  id: string;
  slug: string;
  title: string;
  status: string;
  schemaVersion: number;
  content: LessonContent;
}

export interface LessonContent {
  id?: string;
  subject?: string;
  grade?: number;
  unit?: string;
  title?: string;
  objectives?: string[];
  estimatedMinutes?: number;
  blocks?: LessonBlock[];
  exercises?: LessonExercise[];
  homework?: LessonExercise[];
}

export type VerdictKind = "correct" | "incorrect" | "partial" | "manual_review";

/** Ответ engine (SPEC § 3); `correctAnswer` в `/check` всегда null. */
export interface CheckResult {
  /** Заполняется в батче `/attempts/{id}/answers`. */
  exerciseId?: string;
  verdict: VerdictKind;
  score: number;
  maxScore: number;
  feedback: string;
  correctAnswer: null;
}

interface AnswerBase {
  exerciseId: string;
  /**
   * Попытка, к которой относится ответ. В реальном `POST /lessons/{id}/check`
   * поле не принимается (`extra=forbid`); для попытки используется батч
   * `POST /attempts/{id}/answers` (см. отчёт S-09 § 5).
   */
  attemptId?: string;
  /** Сколько подсказок уже открыто (engine: −25 % за каждую). */
  hintsUsed: number;
}

export type AnswerPayload =
  | (AnswerBase & { type: "single_choice"; selectedIndex: number })
  | (AnswerBase & { type: "multi_choice"; selectedIndexes: number[] })
  | (AnswerBase & { type: "numeric_input"; value: string })
  | (AnswerBase & { type: "text_input"; value: string })
  | (AnswerBase & { type: "expression"; value: string })
  | (AnswerBase & {
      type: "fraction";
      numerator: number;
      denominator: number;
    })
  | (AnswerBase & { type: "ordering"; order: string[] })
  | (AnswerBase & { type: "matching"; pairs: Array<[string, string]> })
  | (AnswerBase & { type: "manual_review"; fileName?: string; file?: File });

/** Элемент батча S-05: те же поля, что у ответа, без `attemptId`. */
export interface AnswerItem {
  exerciseId: string;
  type?: string;
  value?: string | number | null;
  selectedIndex?: number | null;
  selectedIndexes?: number[] | null;
  order?: string[] | null;
  pairs?: Array<[string, string]> | null;
  numerator?: number | null;
  denominator?: number | null;
  hintsUsed: number;
}

export interface AnswersBatchResponse {
  attemptId: string;
  items: CheckResult[];
  total: number;
}

export interface AttemptStartPayload {
  lessonId: string;
  assignmentId?: string;
}

export type AttemptStatus = "in_progress" | "finished";

export interface Attempt {
  id: string;
  lessonId: string;
  lessonSlug?: string;
  lessonTitle?: string;
  assignmentId?: string | null;
  status: AttemptStatus;
  startedAt: string;
  finishedAt?: string | null;
  score?: number;
  maxScore?: number;
}

/** Сохранённый ответ попытки; `solutionSteps` — только после finish. */
export interface AttemptAnswer {
  exerciseId: string;
  verdict: VerdictKind;
  score: number;
  maxScore: number;
  hintsUsed: number;
  feedback: string;
  payload?: Record<string, unknown>;
  correctAnswer?: unknown;
  solutionSteps: string[];
}

export interface AttemptResult extends Attempt {
  score: number;
  maxScore: number;
  answers: AttemptAnswer[];
}
