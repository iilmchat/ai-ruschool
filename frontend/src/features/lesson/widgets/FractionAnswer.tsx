import { useT } from "../../../shared/i18n";
import { Input } from "../../../shared/ui";

interface FractionAnswerProps {
  /** Префикс id для двух полей. */
  id?: string;
  numerator: string;
  denominator: string;
  onChange(numerator: string, denominator: string): void;
  disabled?: boolean;
}

/** Дробь: числитель и знаменатель отдельными числовыми полями. */
export function FractionAnswer({
  id,
  numerator,
  denominator,
  onChange,
  disabled,
}: FractionAnswerProps) {
  const t = useT();
  const prefix = id ?? "fraction";
  return (
    <fieldset className="widget fraction-answer" disabled={disabled}>
      <legend className="widget__legend">{t("lesson.answer.fraction")}</legend>
      <p className="hint">{t("lesson.answer.fractionHint")}</p>
      <div className="fraction-answer__row">
        <Input
          id={`${prefix}-numerator`}
          label={t("lesson.answer.numerator")}
          inputMode="numeric"
          autoComplete="off"
          value={numerator}
          onChange={(event) => onChange(event.target.value, denominator)}
          disabled={disabled}
        />
        <span className="fraction-answer__slash" aria-hidden="true">
          /
        </span>
        <Input
          id={`${prefix}-denominator`}
          label={t("lesson.answer.denominator")}
          inputMode="numeric"
          autoComplete="off"
          value={denominator}
          onChange={(event) => onChange(numerator, event.target.value)}
          disabled={disabled}
        />
      </div>
    </fieldset>
  );
}
