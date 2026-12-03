import { cx } from "../lib/cx";

interface ProgressBarProps {
  /** Текущее значение в единицах max (mastery удобно передавать ×100). */
  value: number;
  max?: number;
  /** Доступное имя (обязательно, если рядом нет видимого заголовка). */
  label: string;
  /** Человекочитаемое значение для скринридера. */
  valueText?: string;
  className?: string;
}

/** Полоса прогресса с role="progressbar" и токенами бренда. */
export function ProgressBar({
  value,
  max = 100,
  label,
  valueText,
  className,
}: ProgressBarProps) {
  const safeMax = max > 0 ? max : 100;
  const safeValue = Math.min(Math.max(value, 0), safeMax);
  const percent = Math.round((safeValue / safeMax) * 100);
  return (
    <div
      className={cx("ui-progress", className)}
      role="progressbar"
      aria-label={label}
      aria-valuemin={0}
      aria-valuemax={safeMax}
      aria-valuenow={safeValue}
      aria-valuetext={valueText}
    >
      <span className="ui-progress__fill" style={{ width: `${percent}%` }} />
    </div>
  );
}
