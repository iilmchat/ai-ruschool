import { useId } from "react";
import { useT } from "../../shared/i18n";
import { Button } from "../../shared/ui";
import { MarkdownMath } from "./MarkdownMath";

interface HintLadderProps {
  hints: string[];
  used: number;
  onUse(): void;
  disabled?: boolean;
}

/**
 * Лестница подсказок: выдаёт следующую по одной, показывает счётчик и
 * предупреждение о снижении балла (−25 % за каждую, SPEC § 3.2).
 */
export function HintLadder({ hints, used, onUse, disabled }: HintLadderProps) {
  const t = useT();
  const noteId = useId();
  const exhausted = used >= hints.length;

  return (
    <div className="hint-ladder">
      <div className="hint-ladder__row">
        <Button
          variant="secondary"
          onClick={onUse}
          disabled={disabled || exhausted || hints.length === 0}
          aria-describedby={noteId}
        >
          {exhausted
            ? t("lesson.hintExhausted")
            : t("lesson.hintNext", { current: used + 1, total: hints.length })}
        </Button>
        <span className="hint-ladder__count">{t("lesson.hintUsed", { count: used })}</span>
      </div>
      <p className="hint" id={noteId}>
        {t("lesson.hintPenalty")}
      </p>

      {used > 0 ? (
        <div className="hint-ladder__revealed" aria-live="polite">
          <ol className="hint-list">
            {hints.slice(0, used).map((hint, index) => (
              <li key={hint} className="hint-list__item">
                <span className="hint-list__label">
                  {t("lesson.hintLabel", { number: index + 1 })}:
                </span>{" "}
                <MarkdownMath text={hint} inline />
              </li>
            ))}
          </ol>
        </div>
      ) : null}
    </div>
  );
}
