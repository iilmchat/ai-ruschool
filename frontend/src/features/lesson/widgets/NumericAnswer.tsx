import { useId } from "react";
import { useT } from "../../../shared/i18n";
import { Input } from "../../../shared/ui";

interface NumericAnswerProps {
  /** Уникальный id поля: в уроке несколько числовых заданий. */
  id?: string;
  value: string;
  onChange(value: string): void;
  disabled?: boolean;
}

/** Числовой ответ: обычная клавиатура, запятая и точка равноправны. */
export function NumericAnswer({ id, value, onChange, disabled }: NumericAnswerProps) {
  const t = useT();
  const autoId = useId();
  return (
    <div className="widget">
      <Input
        id={id ?? `numeric-${autoId}`}
        label={t("lesson.answer.numeric")}
        hint={t("lesson.answer.numericHint")}
        placeholder={t("lesson.answer.numericPlaceholder")}
        inputMode="decimal"
        autoComplete="off"
        value={value}
        onChange={(event) => onChange(event.target.value)}
        disabled={disabled}
      />
    </div>
  );
}
