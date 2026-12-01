import { useT } from "../../shared/i18n";
import { Card } from "../../shared/ui";
import { formatScore } from "./format";

interface MasteryWidgetProps {
  score: number;
  maxScore: number;
  checked: number;
  total: number;
}

/** Заглушка «мастерство»: предварительный прогресс, реальный API — S-05. */
export function MasteryWidget({ score, maxScore, checked, total }: MasteryWidgetProps) {
  const t = useT();
  const percent = maxScore > 0 ? Math.round((score / maxScore) * 100) : 0;

  return (
    <Card title={t("lesson.progress.mastery")} className="mastery">
      <div
        className="mastery__bar"
        role="progressbar"
        aria-label={t("lesson.progress.mastery")}
        aria-valuemin={0}
        aria-valuemax={maxScore}
        aria-valuenow={score}
        aria-valuetext={t("lesson.progress.checked", { checked, total })}
      >
        <span className="mastery__fill" style={{ width: `${percent}%` }} />
      </div>
      <p className="mastery__score">
        {t("lesson.score", { score: formatScore(score), max: formatScore(maxScore) })}
      </p>
      <p className="mastery__checked">{t("lesson.progress.checked", { checked, total })}</p>
      <p className="hint">{t("lesson.progress.stub")}</p>
    </Card>
  );
}
