import { useEffect, useRef, useState } from "react";
import { Link, useParams, useSearchParams } from "react-router-dom";
import {
  api,
  isApiError,
  toAnswerItem,
  type AnswerPayload,
  type Attempt,
  type AttemptResult,
  type CheckResult,
  type LessonDetail,
  type LessonExercise,
} from "../../shared/api";
import { useT } from "../../shared/i18n";
import { Alert, Button, SpinnerBlock } from "../../shared/ui";
import { errorText } from "../auth/errors";
import { BlockRenderer } from "./BlockRenderer";
import { ExerciseCard, type ExerciseAnswer } from "./ExerciseCard";
import { DEMO_LESSON_ID } from "./lessonIds";
import { MasteryWidget } from "./MasteryWidget";
import { MarkdownMath } from "./MarkdownMath";
import { ResultScreen } from "./ResultScreen";
import { formatScore } from "./format";
import "./lesson.css";

type PlayerState =
  | { status: "loading" }
  | { status: "error"; message: string; notFound: boolean }
  | {
      status: "ready";
      lesson: LessonDetail;
      attempt: Attempt | null;
      readOnly: boolean;
    };

/**
 * Плеер урока: блоки контента, задания classwork/homework, подсказки,
 * серверная проверка через батч попытки и экран результата после finish.
 */
export function LessonPlayer() {
  const t = useT();
  const { id } = useParams<{ id: string }>();
  const [searchParams] = useSearchParams();
  const lessonId = id && id.trim().length > 0 ? id : DEMO_LESSON_ID;
  const assignmentId = searchParams.get("assignmentId") ?? undefined;
  const assignmentKind = searchParams.get("kind") === "homework" ? "homework" : "classwork";

  const [state, setState] = useState<PlayerState>({ status: "loading" });
  const [verdicts, setVerdicts] = useState<Record<string, CheckResult>>({});
  const [result, setResult] = useState<AttemptResult | null>(null);
  const [resetKey, setResetKey] = useState(0);
  const [finishing, setFinishing] = useState(false);
  const [finishError, setFinishError] = useState<string | null>(null);
  const startRef = useRef<{ key: string; promise: Promise<Attempt> } | null>(null);

  useEffect(() => {
    let cancelled = false;
    setState({ status: "loading" });
    setVerdicts({});
    setResult(null);
    setFinishError(null);

    const attemptKey = `${lessonId}:${assignmentId ?? ""}`;
    const startAttempt = (): Promise<Attempt> => {
      if (!startRef.current || startRef.current.key !== attemptKey) {
        startRef.current = {
          key: attemptKey,
          promise: api.startAttempt({ lessonId, assignmentId }),
        };
      }
      return startRef.current.promise;
    };

    void (async () => {
      try {
        const lesson = await api.getLesson(lessonId);
        let attempt: Attempt | null = null;
        let readOnly = false;
        try {
          attempt = await startAttempt();
        } catch (error) {
          // Роль без права проходить урок (учитель) — читаем контент.
          if (isApiError(error) && error.status === 403) {
            readOnly = true;
          } else {
            throw error;
          }
        }
        if (!cancelled) {
          setState({ status: "ready", lesson, attempt, readOnly });
        }
      } catch (error) {
        if (!cancelled) {
          setState({
            status: "error",
            message:
              isApiError(error) && error.status === 404
                ? t("lesson.notFound")
                : errorText(error, t, "lesson.loadError"),
            notFound: isApiError(error) && error.status === 404,
          });
        }
      }
    })();

    return () => {
      cancelled = true;
    };
  }, [lessonId, assignmentId, resetKey, t]);

  const checkAnswer = async (
    exerciseId: string,
    answer: ExerciseAnswer,
    hintsUsed: number,
  ): Promise<void> => {
    if (state.status !== "ready") {
      return;
    }
    const payload = {
      exerciseId,
      hintsUsed,
      ...(state.attempt ? { attemptId: state.attempt.id } : {}),
      ...answer,
    } as AnswerPayload;

    if (answer.type === "manual_review" && answer.file && state.attempt) {
      // Реальная загрузка в S3/MinIO (S-06) до фиксации ответа.
      await api.uploadSubmission({
        file: answer.file,
        attemptId: state.attempt.id,
        exerciseId,
      });
    }

    let verdict: CheckResult;
    if (state.attempt) {
      const items = await api.submitAnswers(state.attempt.id, [toAnswerItem(payload)]);
      verdict = items[0];
    } else {
      verdict = await api.checkAnswer(state.lesson.id, payload);
    }
    setVerdicts((current) => ({ ...current, [exerciseId]: verdict }));
  };

  const clearVerdict = (exerciseId: string): void => {
    setVerdicts((current) => {
      const next = { ...current };
      delete next[exerciseId];
      return next;
    });
  };

  const finish = async (attempt: Attempt): Promise<void> => {
    setFinishing(true);
    setFinishError(null);
    try {
      await api.finishAttempt(attempt.id);
      // Результат читаем отдельным GET — контракт SPEC § 2.
      const finished = await api.getAttempt(attempt.id);
      setResult(finished);
    } catch (error) {
      setFinishError(errorText(error, t, "lesson.loadError"));
    } finally {
      setFinishing(false);
    }
  };

  const restart = (): void => {
    startRef.current = null;
    setResetKey((current) => current + 1);
  };

  const retry = (): void => {
    startRef.current = null;
    setResetKey((current) => current + 1);
  };

  const focusExercise = (exerciseId: string): void => {
    const target = document.getElementById(`exercise-${exerciseId}`);
    if (!target) {
      return;
    }
    target.focus({ preventScroll: true });
    // Sticky-шапка не должна перекрывать заголовок задания.
    const headerHeight =
      document.querySelector(".topbar")?.getBoundingClientRect().height ?? 0;
    const top = target.getBoundingClientRect().top + window.scrollY - headerHeight - 16;
    window.scrollTo({ top: Math.max(0, top) });
  };

  if (state.status === "loading") {
    return <SpinnerBlock label={t("lesson.loading")} />;
  }

  if (state.status === "error") {
    return (
      <section>
        <header className="page-header">
          <h1>{t("lesson.title")}</h1>
        </header>
        <Alert variant="error">{state.message}</Alert>
        <div className="lesson-error__actions">
          {state.notFound ? null : <Button onClick={retry}>{t("lesson.retry")}</Button>}
          <Link className="ui-button ui-button--secondary" to="/">
            {t("lesson.toDashboard")}
          </Link>
        </div>
      </section>
    );
  }

  const { lesson, attempt, readOnly } = state;
  const exercises: LessonExercise[] =
    assignmentKind === "homework" ? lesson.homework : lesson.exercises;

  if (result) {
    return (
      <ResultScreen
        lesson={lesson}
        exercises={exercises}
        result={result}
        onRestart={restart}
      />
    );
  }

  const checked = exercises.filter((exercise) => verdicts[exercise.id]).length;
  const score = exercises.reduce(
    (sum, exercise) => sum + (verdicts[exercise.id]?.score ?? 0),
    0,
  );
  const maxScore = exercises.reduce((sum, exercise) => sum + exercise.points, 0);

  return (
    <article className="lesson-player">
      <header className="lesson-hero">
        <p className="lesson-hero__meta">
          {t("lesson.minutes", { minutes: lesson.estimatedMinutes })}
        </p>
        <h1>
          <MarkdownMath text={lesson.title} inline />
        </h1>
        {lesson.objectives.length > 0 ? (
          <section className="lesson-objectives" aria-label={t("lesson.objectives")}>
            <h2>{t("lesson.objectives")}</h2>
            <ul>
              {lesson.objectives.map((objective) => (
                <li key={objective}>
                  <MarkdownMath text={objective} inline />
                </li>
              ))}
            </ul>
          </section>
        ) : null}
      </header>

      {readOnly ? <Alert variant="info">{t("lesson.readOnly")}</Alert> : null}

      <div className="lesson-blocks">
        {lesson.blocks.map((block, index) => (
          <BlockRenderer key={`${block.type}-${index}`} block={block} />
        ))}
      </div>

      <div className="lesson-progress">
        <MasteryWidget
          score={score}
          maxScore={maxScore}
          checked={checked}
          total={exercises.length}
        />
        <div className="lesson-progress__summary">
          <span className="lesson-progress__score">
            {t("lesson.score", {
              score: formatScore(score),
              max: formatScore(maxScore),
            })}
          </span>
          <span className="hint">
            {t("lesson.progress.checked", { checked, total: exercises.length })}
          </span>
        </div>
      </div>

      <nav className="exercise-nav" aria-label={t("lesson.exerciseNav")}>
        {exercises.map((exercise, index) => (
          <button
            key={exercise.id}
            type="button"
            className="exercise-nav__item"
            aria-label={t("lesson.goToExercise", { number: index + 1 })}
            onClick={() => focusExercise(exercise.id)}
          >
            {index + 1}
          </button>
        ))}
      </nav>

      <div className="exercise-list">
        {exercises.map((exercise, index) => (
          <ExerciseCard
            key={exercise.id}
            exercise={exercise}
            number={index + 1}
            verdict={verdicts[exercise.id] ?? null}
            onCheck={(answer, hintsUsed) => checkAnswer(exercise.id, answer, hintsUsed)}
            onClearVerdict={() => clearVerdict(exercise.id)}
            readOnly={readOnly}
          />
        ))}
      </div>

      {attempt && !readOnly ? (
        <section className="lesson-finish" aria-labelledby="lesson-finish-title">
          <h2 id="lesson-finish-title">{t("lesson.finish")}</h2>
          <p>{t("lesson.finishHint")}</p>
          {finishError ? <Alert variant="error">{finishError}</Alert> : null}
          <Button
            size="lg"
            loading={finishing}
            disabled={checked === 0}
            onClick={() => void finish(attempt)}
          >
            {finishing ? t("lesson.finishing") : t("lesson.finish")}
          </Button>
        </section>
      ) : null}
    </article>
  );
}
