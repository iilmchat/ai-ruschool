import { useT } from "../../../shared/i18n";
import { cx } from "../../../shared/lib/cx";
import { MarkdownMath } from "../MarkdownMath";

interface MultiChoiceProps {
  options: string[];
  value: number[];
  onChange(value: number[]): void;
  disabled?: boolean;
}

/** Несколько вариантов: чекбоксы, выбранные индексы без дубликатов. */
export function MultiChoice({ options, value, onChange, disabled }: MultiChoiceProps) {
  const t = useT();

  const toggle = (index: number): void => {
    onChange(
      value.includes(index) ? value.filter((item) => item !== index) : [...value, index],
    );
  };

  return (
    <fieldset className="widget" disabled={disabled}>
      <legend className="widget__legend">{t("lesson.answer.multi")}</legend>
      <div className="choice-list">
        {options.map((option, index) => (
          <label
            key={`${option}-${index}`}
            className={cx("choice", value.includes(index) && "choice--selected")}
          >
            <input
              type="checkbox"
              value={index}
              checked={value.includes(index)}
              onChange={() => toggle(index)}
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
