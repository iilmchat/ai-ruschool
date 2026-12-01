import type { TranslationKey, TranslationParams } from "./ru";

/**
 * Тип функции перевода: ключ ограничен словарём, параметры — `{name}`.
 * Вынесен отдельно, чтобы i18n-провайдер и словарь не создавали цикл импортов.
 */
export type Translate = (key: TranslationKey, params?: TranslationParams) => string;

/** Форматирование ISO-даты в человекочитаемый вид (локаль RU, UTC-источник). */
export function formatDate(iso: string): string {
  const date = new Date(iso);
  if (Number.isNaN(date.getTime())) {
    return iso;
  }
  return new Intl.DateTimeFormat("ru-RU", {
    day: "numeric",
    month: "long",
    year: "numeric",
  }).format(date);
}
