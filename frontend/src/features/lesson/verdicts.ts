import type { VerdictKind } from "../../shared/api";
import type { TranslationKey } from "../../shared/i18n";

/** Человеческие подписи вердиктов и варианты Alert (SPEC § 3). */
export const VERDICT_LABEL: Record<VerdictKind, TranslationKey> = {
  correct: "lesson.verdict.correct",
  incorrect: "lesson.verdict.incorrect",
  partial: "lesson.verdict.partial",
  manual_review: "lesson.verdict.manual_review",
};

export const VERDICT_VARIANT: Record<VerdictKind, "success" | "error" | "warning" | "info"> = {
  correct: "success",
  incorrect: "error",
  partial: "warning",
  manual_review: "info",
};
