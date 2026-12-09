import { useId } from "react";
import { useT } from "../../../shared/i18n";
import { Input } from "../../../shared/ui";

interface TextAnswerProps {
  id?: string;
  value: string;
  /** true — ответ-выражение: без проверки орфографии, с примером 2x. */
  expression?: boolean;
  onChange(value: string): void;
  disabled?: boolean;
}

/** Текстовый ответ: свободный текст или математическое выражение. */
export function TextAnswer({
  id,
  value,
  expression = false,
  onChange,
  disabled,
}: TextAnswerProps) {
  const t = useT();
  const autoId = useId();
  return (
    <div className="widget">
      <Input
        id={id ?? `text-${autoId}`}
        label={t(
          expression ? "lesson.answer.expression" : "lesson.answer.text",
        )}
        hint={t(
          expression
            ? "lesson.answer.expressionHint"
            : "lesson.answer.textHint",
        )}
        placeholder={t(
          expression
            ? "lesson.answer.expressionPlaceholder"
            : "lesson.answer.textPlaceholder",
        )}
        autoComplete="off"
        spellCheck={expression ? false : undefined}
        value={value}
        onChange={(event) => onChange(event.target.value)}
        disabled={disabled}
      />
    </div>
  );
}
