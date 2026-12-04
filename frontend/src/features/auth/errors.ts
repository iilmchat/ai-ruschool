import { isApiError } from "../../shared/api";
import type { Translate, TranslationKey } from "../../shared/i18n";

/**
 * Машинные коды API (SPEC § 1, KI-016, S-06) → дружелюбные RU-тексты.
 * Если кода нет в таблице, показываем сообщение backend; иначе — общий текст.
 */
const CODE_KEYS: Record<string, TranslationKey> = {
  validation_error: "error.validation_error",
  invalid_credentials: "error.invalid_credentials",
  email_taken: "error.email_taken",
  unauthorized: "error.unauthorized",
  refresh_invalid: "error.refresh_invalid",
  forbidden: "error.forbidden",
  not_found: "error.not_found",
  class_not_found: "error.class_not_found",
  assignment_not_found: "error.assignment_not_found",
  attempt_not_found: "error.attempt_not_found",
  submission_not_found: "error.submission_not_found",
  lesson_not_published: "error.lesson_not_published",
  lesson_not_found: "error.lesson_not_found",
  exercise_not_found: "error.not_found",
  consent_required: "error.consent_required",
  file_too_large: "error.file_too_large",
  invalid_file_type: "error.invalid_file_type",
  submission_limit_reached: "error.submission_limit_reached",
  storage_error: "error.storage_error",
  conflict: "error.conflict",
  bad_json: "error.bad_json",
  self_protection: "error.self_protection",
  user_not_found: "error.user_not_found",
  provider_not_found: "error.provider_not_found",
  invalid_provider_kind: "error.invalid_provider_kind",
  invalid_provider_url: "error.invalid_provider_url",
  rate_limited: "error.rate_limited",
  ai_unavailable: "error.ai_unavailable",
  submission_not_ready: "error.submission_not_ready",
};

export function errorText(
  error: unknown,
  t: Translate,
  fallback: TranslationKey = "common.unknownError",
): string {
  if (isApiError(error)) {
    if (error.code === "network_error") {
      return t("common.networkError");
    }
    const key = CODE_KEYS[error.code];
    if (key) {
      return t(key);
    }
    if (error.message.length > 0) {
      return error.message;
    }
  }
  return t(fallback);
}
