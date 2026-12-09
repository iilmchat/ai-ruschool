import { useId, useState, type ReactNode } from "react";
import type { CheckResult, LessonExercise } from "../../shared/api";
import { useT } from "../../shared/i18n";
import { Alert, Button } from "../../shared/ui";
import { errorText } from "../auth/errors";
import { formatScore } from "./format";
import { HintLadder } from "./HintLadder";
import { MarkdownMath } from "./MarkdownMath";
import { VERDICT_LABEL, VERDICT_VARIANT } from "./verdicts";
import {
  FractionAnswer,
  ManualUpload,
  Matching,
  MultiChoice,
  NumericAnswer,
  Ordering,
  SingleChoice,
  TextAnswer,
} from "./widgets";

/** Не дублируем «Верно.» перед серверным «Верно! …». */
function startsWithLabel(feedback: string, label: string): boolean {
  const normalizedFeedback = feedback.trim().toLocaleLowerCase("ru");
  const normalizedLabel = label.trim().toLocaleLowerCase("ru");
  return (
    normalizedFeedback.startsWith(normalizedLabel) ||
    normalizedFeedback.startsWith(`${normalizedLabel}!`)
  );
}

/** Ответ без служебных полей: их добавляет карточка (id, попытка, подсказки). */
export type ExerciseAnswer =
  | { type: "single_choice"; selectedIndex: number }
  | { type: "multi_choice"; selectedIndexes: number[] }
  | { type: "numeric_input"; value: string }
  | { type: "text_input"; value: string }
  | { type: "expression"; value: string }
  | { type: "fraction"; numerator: number; denominator: number }
  | { type: "ordering"; order: string[] }
  | { type: "matching"; pairs: Array<[string, string]> }
  | { type: "manual_review"; file: File | null };

interface ExerciseCardProps {
  exercise: LessonExercise;
  number: number;
  verdict: CheckResult | null;
  onCheck(answer: ExerciseAnswer, hintsUsed: number): Promise<void>;
  onClearVerdict(): void;
  readOnly?: boolean;
}

/**
 * Карточка задания: виджет по типу, лестница подсказок и обратная связь.
 * Вердикт приходит только от API — локально правильность не вычисляется.
 */
export function ExerciseCard({
  exercise,
  number,
  verdict,
  onCheck,
  onClearVerdict,
  readOnly = false,
}: ExerciseCardProps) {
  const t = useT();
  const promptId = useId();
  const numericId = `answer-${exercise.id}`;

  const [single, setSingle] = useState<number | null>(null);
  const [multi, setMulti] = useState<number[]>([]);
  const [numeric, setNumeric] = useState("");
  const [text, setText] = useState("");
  const [numerator, setNumerator] = useState("");
  const [denominator, setDenominator] = useState("");
  const [order, setOrder] = useState<string[]>(exercise.items ?? []);
  const [matching, setMatching] = useState<Record<string, string>>({});
  const [file, setFile] = useState<File | null>(null);
  const [hintsUsed, setHintsUsed] = useState(0);
  const [busy, setBusy] = useState(false);
  const [localError, setLocalError] = useState<string | null>(null);

  const changed = (): void => {
    setLocalError(null);
    if (verdict) {
      onClearVerdict();
    }
  };

  const buildAnswer = (): ExerciseAnswer | null => {
    switch (exercise.type) {
      case "single_choice":
        return single === null ? null : { type: "single_choice", selectedIndex: single };
      case "multi_choice":
        return multi.length === 0 ? null : { type: "multi_choice", selectedIndexes: multi };
      case "numeric_input":
        return numeric.trim().length === 0
          ? null
          : { type: "numeric_input", value: numeric.trim() };
      case "text_input":
        return text.trim().length === 0
          ? null
          : { type: "text_input", value: text.trim() };
      case "expression":
        return text.trim().length === 0
          ? null
          : { type: "expression", value: text.trim() };
      case "fraction": {
        const top = Number(numerator);
        const bottom = Number(denominator);
        return numerator.trim() === "" ||
          denominator.trim() === "" ||
          !Number.isInteger(top) ||
          !Number.isInteger(bottom) ||
          bottom === 0
          ? null
          : { type: "fraction", numerator: top, denominator: bottom };
      }
      case "ordering":
        return order.length === 0 ? null : { type: "ordering", order };
      case "matching": {
        const pairs = (exercise.pairs ?? [])
          .map((pair): [string, string] => [pair.left, matching[pair.left] ?? ""])
          .filter(([, right]) => right.length > 0);
        return pairs.length === (exercise.pairs ?? []).length
          ? { type: "matching", pairs }
          : null;
      }
      case "manual_review":
        return file ? { type: "manual_review", file } : null;
      default:
        return null;
    }
  };

  const submit = async (): Promise<void> => {
    const answer = buildAnswer();
    if (!answer) {
      setLocalError(t("lesson.answer.required"));
      return;
    }
    setLocalError(null);
    setBusy(true);
    try {
      await onCheck(answer, hintsUsed);
    } catch (error) {
      setLocalError(errorText(error, t, "lesson.loadError"));
    } finally {
      setBusy(false);
    }
  };

  const revealHint = (): void => {
    setHintsUsed((current) => Math.min(current + 1, exercise.hints.length));
  };

  const widget = (): ReactNode => {
    switch (exercise.type) {
      case "single_choice":
        return (
          <SingleChoice
            options={exercise.options ?? []}
            value={single}
            onChange={(value) => {
              setSingle(value);
              changed();
            }}
            disabled={readOnly}
          />
        );
      case "multi_choice":
        return (
          <MultiChoice
            options={exercise.options ?? []}
            value={multi}
            onChange={(value) => {
              setMulti(value);
              changed();
            }}
            disabled={readOnly}
          />
        );
      case "numeric_input":
        return (
          <NumericAnswer
            id={numericId}
            value={numeric}
            onChange={(value) => {
              setNumeric(value);
              changed();
            }}
            disabled={readOnly}
          />
        );
      case "text_input":
      case "expression":
        return (
          <TextAnswer
            id={numericId}
            value={text}
            expression={exercise.type === "expression"}
            onChange={(value) => {
              setText(value);
              changed();
            }}
            disabled={readOnly}
          />
        );
      case "fraction":
        return (
          <FractionAnswer
            id={numericId}
            numerator={numerator}
            denominator={denominator}
            onChange={(nextNumerator, nextDenominator) => {
              setNumerator(nextNumerator);
              setDenominator(nextDenominator);
              changed();
            }}
            disabled={readOnly}
          />
        );
      case "ordering":
        return (
          <Ordering
            items={exercise.items ?? []}
            value={order}
            onChange={(value) => {
              setOrder(value);
              changed();
            }}
            disabled={readOnly}
          />
        );
      case "matching":
        return (
          <Matching
            pairs={exercise.pairs ?? []}
            value={matching}
            onChange={(value) => {
              setMatching(value);
              changed();
            }}
            disabled={readOnly}
          />
        );
      case "manual_review":
        return (
          <ManualUpload
            file={file}
            onChange={(selected) => {
              setFile(selected);
              changed();
            }}
            disabled={readOnly}
          />
        );
      default:
        return <p>{t("lesson.answer.required")}</p>;
    }
  };

  return (
    <section
      className="exercise"
      id={`exercise-${exercise.id}`}
      tabIndex={-1}
      aria-labelledby={`exercise-${exercise.id}-title`}
      aria-describedby={promptId}
    >
      <header className="exercise__head">
        <h2 className="exercise__title" id={`exercise-${exercise.id}-title`}>
          {t("lesson.exercise", { number })}
        </h2>
        <span className="exercise__points">
          {t("lesson.exercisePoints", { points: exercise.points })}
        </span>
      </header>
      <p className="exercise__prompt" id={promptId}>
        <MarkdownMath text={exercise.prompt} inline />
      </p>

      {widget()}

      {readOnly ? null : (
        <div className="exercise__actions">
          <HintLadder
            hints={exercise.hints}
            used={hintsUsed}
            onUse={revealHint}
            disabled={busy}
          />
          <div className="exercise__check">
            <Button size="lg" onClick={() => void submit()} loading={busy}>
              {busy
                ? t("lesson.checking")
                : verdict
                  ? t("lesson.checkAgain")
                  : t("lesson.check")}
            </Button>
          </div>
        </div>
      )}

      {localError ? <Alert variant="error">{localError}</Alert> : null}

      {verdict ? (
        <Alert variant={VERDICT_VARIANT[verdict.verdict]} className="verdict">
          {startsWithLabel(verdict.feedback, t(VERDICT_LABEL[verdict.verdict])) ? null : (
            <strong>{t(VERDICT_LABEL[verdict.verdict])}.</strong>
          )}{" "}
          <MarkdownMath text={verdict.feedback} inline />{" "}
          <span className="verdict__score">
            {t("lesson.score", {
              score: formatScore(verdict.score),
              max: formatScore(verdict.maxScore),
            })}
          </span>
        </Alert>
      ) : null}
    </section>
  );
}
