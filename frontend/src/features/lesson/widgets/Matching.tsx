import { useId } from "react";
import { useT } from "../../../shared/i18n";
import { MathSelect } from "../../../shared/ui";
import { plainMathText } from "../../../shared/lib/plainMath";
import { MarkdownMath } from "../MarkdownMath";

interface MatchingProps {
  pairs: Array<{ left: string; right: string }>;
  /** Выбранный ответ для каждого левого элемента. */
  value: Record<string, string>;
  onChange(value: Record<string, string>): void;
  disabled?: boolean;
}

/** Соединение пар: для каждого примера — список ответов с KaTeX-разметкой. */
export function Matching({ pairs, value, onChange, disabled }: MatchingProps) {
  const t = useT();
  const groupId = useId();
  const options = Array.from(new Set(pairs.map((pair) => pair.right)));

  const select = (left: string, right: string): void => {
    onChange({ ...value, [left]: right });
  };

  return (
    <fieldset className="widget" disabled={disabled}>
      <legend className="widget__legend">{t("lesson.answer.matching")}</legend>
      <p className="hint">{t("lesson.answer.matchingHint")}</p>
      <ul className="matching-list">
        {pairs.map((pair, index) => {
          const selectId = `${groupId}-${index}`;
          return (
            <li key={pair.left} className="matching-row">
              <label className="matching-row__label" htmlFor={selectId}>
                <MarkdownMath text={pair.left} inline />
              </label>
              <MathSelect
                id={selectId}
                className="matching-row__select"
                value={value[pair.left] ?? ""}
                options={options.map((option) => ({
                  value: option,
                  label: option,
                }))}
                placeholder={t("lesson.answer.selectPlaceholder")}
                onChange={(next) => select(pair.left, next)}
                disabled={disabled}
                ariaLabel={plainMathText(pair.left)}
              />
            </li>
          );
        })}
      </ul>
    </fieldset>
  );
}
