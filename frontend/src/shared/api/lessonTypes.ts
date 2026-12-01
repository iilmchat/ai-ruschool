/** DTO плеера урока: контент lesson.v1, проверка ответа и попытки (SPEC § 2–3). */

export type LessonBlockType = "theory" | "example" | "note" | "media";

/** Блок теории/примера/заметки или медиа-заглушка. */
export interface LessonBlock {
  type: LessonBlockType;
  /** Markdown-текст блока. */
  content: string;
  /** Ссылка на медиа; пока контент не опубликован — null. */
  mediaUrl?: string | null;
}

/** Типы заданий, которые умеет показывать плеер S-08. */
export type ExerciseType =
  | "single_choice"
  | "multi_choice"
  | "numeric_input"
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
  exercises: LessonExercise[];
}

export type VerdictKind = "correct" | "incorrect" | "partial" | "manual_review";

/** Ответ engine (SPEC § 3); `correctAnswer` в `/check` всегда null. */
export interface CheckResult {
  verdict: VerdictKind;
  score: number;
  maxScore: number;
  feedback: string;
  correctAnswer: null;
}

interface AnswerBase {
  exerciseId: string;
  /** Попытка, к которой относится ответ (мок-расширение SPEC § 2, см. отчёт S-08 § 5). */
  attemptId?: string;
  /** Сколько подсказок уже открыто (engine: −25 % за каждую). */
  hintsUsed: number;
}

export type AnswerPayload =
  | (AnswerBase & { type: "single_choice"; selectedIndex: number })
  | (AnswerBase & { type: "multi_choice"; selectedIndexes: number[] })
  | (AnswerBase & { type: "numeric_input"; value: string })
  | (AnswerBase & { type: "ordering"; order: string[] })
  | (AnswerBase & { type: "matching"; pairs: Array<[string, string]> })
  | (AnswerBase & { type: "manual_review"; fileName?: string });

export interface AttemptStartPayload {
  lessonId: string;
  assignmentId?: string;
}

export type AttemptStatus = "in_progress" | "finished";

export interface Attempt {
  id: string;
  lessonId: string;
  status: AttemptStatus;
  startedAt: string;
  finishedAt?: string | null;
}

/** Разбор задания в результате попытки: `solutionSteps` только после finish. */
export interface AttemptExerciseResult {
  exerciseId: string;
  /** null — задание не проверялось. */
  verdict: VerdictKind | null;
  score: number;
  maxScore: number;
  hintsUsed: number;
  solutionSteps: string[];
}

export interface AttemptResult extends Attempt {
  score: number;
  maxScore: number;
  exercises: AttemptExerciseResult[];
}
