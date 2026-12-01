import { isApiError } from "../../shared/api";
import type { Translate } from "../../shared/i18n";
import type { TranslationKey } from "../../shared/i18n";

/**
 * Единый перевод ошибки API в дружелюбный текст. Сетевая ошибка и неизвестный
 * сбой получают словарные формулировки; остальное — сообщение backend (SPEC § 1).
 */
export function errorText(
  error: unknown,
  t: Translate,
  fallback: TranslationKey = "common.unknownError",
): string {
  if (isApiError(error)) {
    if (error.code === "network_error") {
      return t("common.networkError");
    }
    if (error.message.length > 0) {
      return error.message;
    }
  }
  return t(fallback);
}
