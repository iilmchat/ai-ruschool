import { useId, type InputHTMLAttributes } from "react";
import { useT } from "../i18n";
import { cx } from "../lib/cx";

export interface InputProps
  extends Omit<InputHTMLAttributes<HTMLInputElement>, "id" | "aria-invalid"> {
  /** Видимая подпись поля — обязательна для доступности. */
  label: string;
  /** Пояснение под полем (формат, пример). */
  hint?: string;
  /** Текст ошибки; включает `aria-invalid` и красную рамку. */
  error?: string;
  /** Пометка «необязательно» рядом с подписью. */
  optional?: boolean;
  id?: string;
}

/**
 * Текстовое поле ui-kit: подпись, подсказка и ошибка связаны через
 * `aria-describedby`, ошибка объявляется как `role="alert"`.
 */
export function Input({
  label,
  hint,
  error,
  optional = false,
  id,
  className,
  required,
  ...rest
}: InputProps) {
  const t = useT();
  const autoId = useId();
  const inputId = id ?? `input-${autoId}`;
  const hintId = hint ? `${inputId}-hint` : undefined;
  const errorId = error ? `${inputId}-error` : undefined;
  const describedBy = [hintId, errorId].filter(Boolean).join(" ") || undefined;

  return (
    <div className={cx("ui-field", className)}>
      <label className="ui-field__label" htmlFor={inputId}>
        {label}
        {optional ? <span className="ui-field__optional"> ({t("common.optional")})</span> : null}
      </label>
      <input
        id={inputId}
        className="ui-input"
        required={required}
        aria-invalid={error ? true : undefined}
        aria-describedby={describedBy}
        {...rest}
      />
      {hint ? (
        <p className="ui-field__hint" id={hintId}>
          {hint}
        </p>
      ) : null}
      {error ? (
        <p className="ui-field__error" id={errorId} role="alert">
          {error}
        </p>
      ) : null}
    </div>
  );
}
