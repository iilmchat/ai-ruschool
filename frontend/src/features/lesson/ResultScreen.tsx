import { useEffect, useRef } from "react";
import { Link } from "react-router-dom";
import type { AttemptResult, LessonDetail, LessonExercise } from "../../shared/api";
import { useT } from "../../shared/i18n";
import { Button } from "../../shared/ui";
import { formatScore, percentOf } from "./format";
import { MarkdownMath } from "./MarkdownMath";
import { VERDICT_LABEL } from "./verdicts";

interface ResultScreenProps {
  lesson: LessonDetail;
  /** Набор заданий попытки: classwork или homework. */
  exercises: LessonExercise[];
  result: AttemptResult;
  onRestart(): void;
}

/**
 * Экран результата попытки. Разбор `solutionSteps` показывается только здесь —
 * после `POST /attempts/{id}/finish` (SPEC § 3, CONTENT_MODEL § 4).
 */
export function ResultScreen({ lesson, exercises, result, onRestart }: ResultScreenProps) {
  const t = useT();
  const titleRef = useRef<HTMLHeadingElement>(null);

  useEffect(() => {
    titleRef.current?.focus();
  }, []);

  const percent = percentOf(result.score, result.maxScore);

  return (
    <section className="lesson-result">
      <header className="lesson-result__hero">
        <h1 ref={titleRef} tabIndex={-1}>
          {t("lesson.result.title")}
        </h1>
        <p className="page-subtitle">
          <MarkdownMath text={lesson.title} inline />
        </p>
        <p className="lesson-result__score">
          <span className="lesson-result__value">
            {t("lesson.result.score", {
              score: formatScore(result.score),
              max: formatScore(result.maxScore),
            })}
          </span>
          <span className="lesson-result__percent">
            {t("lesson.result.percent", { percent })}
          </span>
        </p>
      </header>

      <h2>{t("lesson.result.breakdown")}</h2>
      <ol className="result-list">
        {exercises.map((exercise, index) => {
          const item = result.answers.find((entry) => entry.exerciseId === exercise.id);
          return (
            <li key={exercise.id} className="result-item">
              <h3 className="result-item__title">
                {t("lesson.result.exercise", { number: index + 1 })}:{" "}
                <MarkdownMath text={exercise.prompt} inline />
              </h3>
              <p className="result-item__verdict">
                {item
                  ? `${t(VERDICT_LABEL[item.verdict])} · ${t("lesson.score", {
                      score: formatScore(item.score),
                      max: formatScore(item.maxScore),
                    })}`
                  : t("lesson.result.untouched")}
              </p>
              <div className="result-solution">
                <h4 className="result-solution__title">{t("lesson.result.solution")}</h4>
                {item && item.solutionSteps.length > 0 ? (
                  <ol className="result-solution__steps">
                    {item.solutionSteps.map((step) => (
                      <li key={step}>
                        <MarkdownMath text={step} inline />
                      </li>
                    ))}
                  </ol>
                ) : (
                  <p className="hint">{t("lesson.result.noSolution")}</p>
                )}
              </div>
            </li>
          );
        })}
      </ol>

      <div className="result-actions">
        <Button size="lg" onClick={onRestart}>
          {t("lesson.result.restart")}
        </Button>
        <Link className="ui-button ui-button--secondary ui-button--lg" to="/homework">
          {t("lesson.result.homework")}
        </Link>
      </div>
    </section>
  );
}
