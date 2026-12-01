/** Форматирование баллов и процентов для RU-интерфейса. */

export function formatScore(value: number): string {
  return value.toLocaleString("ru-RU", { maximumFractionDigits: 2 });
}

/** Процент выполнения 0–100, округлённый до целого. */
export function percentOf(score: number, maxScore: number): number {
  if (maxScore <= 0) {
    return 0;
  }
  return Math.round((score / maxScore) * 100);
}
