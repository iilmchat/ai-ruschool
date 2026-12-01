import type { CheckResult } from "../lessonTypes";
import type { RawExercise } from "./lessonFixture";

/**
 * Имитация серверного engine внутри мок-транспорта (ADR-003: клиентский UI
 * вердикт не считает). Формула и вердикты повторяют SPEC § 3.2 и S-03:
 * `score = points × доля верных − 25 % × hints_used`, не ниже 0.
 */

const HINT_PENALTY = 0.25;
const EPSILON = 1e-9;

const FEEDBACK = {
  correct: "Отличная работа! Так держать.",
  incorrect: "Попробуй ещё раз или открой подсказку.",
  partial: "Проверь остальное и попробуй ещё раз.",
  manual: "Работа отмечена для проверки учителем.",
} as const;

export interface Evaluation {
  result: CheckResult;
}

export interface EvaluationError {
  error: string;
}

function pointsOf(exercise: RawExercise): number {
  return exercise.points ?? 1;
}

function roundScore(value: number): number {
  return Math.round((value + Number.EPSILON) * 10_000) / 10_000;
}

function fractionVerdict(fraction: number): "correct" | "incorrect" | "partial" {
  if (fraction >= 1 - EPSILON) {
    return "correct";
  }
  if (fraction <= EPSILON) {
    return "incorrect";
  }
  return "partial";
}

function numericValue(raw: unknown): number | null {
  if (typeof raw === "number" && Number.isFinite(raw)) {
    return raw;
  }
  if (typeof raw !== "string") {
    return null;
  }
  const normalized = raw.trim().replace(",", ".");
  if (normalized.length === 0) {
    return null;
  }
  const value = Number(normalized);
  return Number.isFinite(value) ? value : null;
}

function asStringArray(value: unknown): string[] | null {
  return Array.isArray(value) && value.every((item) => typeof item === "string")
    ? (value as string[])
    : null;
}

function asNumberArray(value: unknown): number[] | null {
  return Array.isArray(value) && value.every((item) => Number.isInteger(item))
    ? (value as number[])
    : null;
}

function checkChoice(exercise: RawExercise, answer: Record<string, unknown>): number | EvaluationError {
  const selectedIndex = answer.selectedIndex;
  if (!Number.isInteger(selectedIndex)) {
    return { error: "Выбери один вариант ответа" };
  }
  return selectedIndex === exercise.check.correctIndex ? 1 : 0;
}

function checkChoiceSet(
  exercise: RawExercise,
  answer: Record<string, unknown>,
): number | EvaluationError {
  const selected = asNumberArray(answer.selectedIndexes);
  if (!selected) {
    return { error: "Выбери варианты ответа" };
  }
  const unique = Array.from(new Set(selected));
  const correct = exercise.check.correctIndexes ?? [];
  if (correct.length === 0) {
    return { error: "У задания нет верных вариантов" };
  }
  const hits = unique.filter((index) => correct.includes(index)).length;
  const wrong = unique.filter((index) => !correct.includes(index)).length;
  return Math.max(0, (hits - wrong) / correct.length);
}

function checkNumeric(exercise: RawExercise, answer: Record<string, unknown>): number {
  const expected = numericValue(exercise.check.value);
  const actual = numericValue(answer.value);
  if (expected === null || actual === null) {
    return 0;
  }
  const tolerance = exercise.check.tolerance ?? 0;
  return Math.abs(expected - actual) <= tolerance + EPSILON ? 1 : 0;
}

function checkOrder(exercise: RawExercise, answer: Record<string, unknown>): number | EvaluationError {
  const order = asStringArray(answer.order);
  const correct = exercise.check.correctOrder ?? [];
  if (!order) {
    return { error: "Сначала расставь элементы по порядку" };
  }
  const expectedItems = exercise.items ?? [];
  const sortedActual = [...order].sort();
  const sortedExpected = [...expectedItems].sort();
  if (sortedActual.join("\u0000") !== sortedExpected.join("\u0000")) {
    return { error: "В ответе должны быть все элементы задания" };
  }
  if (correct.length === 0) {
    return 0;
  }
  const matches = order.filter((item, index) => item === correct[index]).length;
  return matches / correct.length;
}

function checkMatching(
  exercise: RawExercise,
  answer: Record<string, unknown>,
): number | EvaluationError {
  if (!Array.isArray(answer.pairs)) {
    return { error: "Соедини пары" };
  }
  const pairs = answer.pairs.filter(
    (pair): pair is [string, string] =>
      Array.isArray(pair) &&
      pair.length === 2 &&
      typeof pair[0] === "string" &&
      typeof pair[1] === "string",
  );
  if (pairs.length !== answer.pairs.length) {
    return { error: "Соедини пары" };
  }
  const chosen = new Map(pairs.map(([left, right]) => [left, right]));
  const correct = exercise.check.correctPairs ?? [];
  if (correct.length === 0) {
    return 0;
  }
  const matches = correct.filter(([left, right]) => chosen.get(left) === right).length;
  return matches / correct.length;
}

function scoreResult(
  exercise: RawExercise,
  verdict: "correct" | "incorrect" | "partial",
  fraction: number,
  hintsUsed: number,
): CheckResult {
  const maxScore = pointsOf(exercise);
  const factor = Math.max(0, 1 - HINT_PENALTY * Math.max(0, hintsUsed));
  return {
    verdict,
    score: roundScore(maxScore * fraction * factor),
    maxScore,
    feedback: FEEDBACK[verdict],
    correctAnswer: null,
  };
}

/** Оценивает ответ по check-спецификации задания; ошибка — неверный payload. */
export function evaluateAnswer(
  exercise: RawExercise,
  answer: Record<string, unknown>,
): Evaluation | EvaluationError {
  const type = answer.type;
  if (type !== exercise.type) {
    return { error: "Тип ответа не совпадает с заданием" };
  }

  const hintsUsed = Number(answer.hintsUsed ?? 0);
  const safeHints = Number.isInteger(hintsUsed) && hintsUsed > 0 ? hintsUsed : 0;

  if (exercise.type === "manual_review") {
    return {
      result: {
        verdict: "manual_review",
        score: 0,
        maxScore: pointsOf(exercise),
        feedback: FEEDBACK.manual,
        correctAnswer: null,
      },
    };
  }

  let fraction: number | EvaluationError;
  switch (exercise.type) {
    case "single_choice":
      fraction = checkChoice(exercise, answer);
      break;
    case "multi_choice":
      fraction = checkChoiceSet(exercise, answer);
      break;
    case "numeric_input":
      fraction = checkNumeric(exercise, answer);
      break;
    case "ordering":
      fraction = checkOrder(exercise, answer);
      break;
    case "matching":
      fraction = checkMatching(exercise, answer);
      break;
    default:
      return { error: "Этот тип задания пока не поддерживается" };
  }

  if (typeof fraction !== "number") {
    return fraction;
  }
  return { result: scoreResult(exercise, fractionVerdict(fraction), fraction, safeHints) };
}
