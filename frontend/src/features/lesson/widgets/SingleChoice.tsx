import { useId } from "react";
import { useT } from "../../../shared/i18n";
import { cx } from "../../../shared/lib/cx";
import { MarkdownMath } from "../MarkdownMath";

interface SingleChoiceProps {
  options: string[];
  value: number | null;
  onChange(value: number): void;
  disabled?: boolean;
}

/** Один вариант ответа: радиокнопки с крупной областью нажатия. */
export function SingleChoice({ options, value, onChange, disabled }: SingleChoiceProps) {
  const t = useT();
  const name = useId();
  return (
    <fieldset className="widget" disabled={disabled}>
      <legend className="widget__legend">{t("lesson.answer.single")}</legend>
      <div className="choice-list">
        {options.map((option, index) => (
          <label
            key={`${option}-${index}`}
            className={cx("choice", value === index && "choice--selected")}
          >
            <input
              type="radio"
              name={name}
              value={index}
              checked={value === index}
              onChange={() => onChange(index)}
              disabled={disabled}
            />
            <span className="choice__text">
              <MarkdownMath text={option} inline />
            </span>
          </label>
        ))}
      </div>
    </fieldset>
  );
}
