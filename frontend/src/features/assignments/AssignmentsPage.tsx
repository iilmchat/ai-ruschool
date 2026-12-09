import { useCallback, useEffect, useState } from "react";
import { Link } from "react-router-dom";
import {
  api,
  isApiError,
  type Assignment,
  type AssignmentKind,
  type AssignmentStatus,
  type Progress,
} from "../../shared/api";
import { formatDate, useT, type TranslationKey } from "../../shared/i18n";
import { Alert, Button, Card, MathText, SpinnerBlock } from "../../shared/ui";
import "./assignments.css";

type PageState =
  | { status: "loading" }
  | { status: "error"; message: string }
  | { status: "ready"; assignments: Assignment[]; progress: Progress | null };

const KIND_LABELS: Record<AssignmentKind, TranslationKey> = {
  classwork: "assignments.kind.classwork",
  homework: "assignments.kind.homework",
};

const STATUS_LABELS: Record<AssignmentStatus, TranslationKey> = {
  pending: "assignments.status.pending",
  completed: "assignments.status.completed",
  overdue: "assignments.status.overdue",
  active: "assignments.status.active",
};

/** Страница «Мои задания»: classwork/homework, сроки и переход в урок. */
export function AssignmentsPage() {
  const t = useT();
  const [state, setState] = useState<PageState>({ status: "loading" });

  const load = useCallback(async () => {
    setState({ status: "loading" });
    try {
      const assignments = await api.listMyAssignments();
      let progress: Progress | null = null;
      try {
        progress = await api.getMyProgress();
      } catch {
        progress = null;
      }
      setState({ status: "ready", assignments, progress });
    } catch (error) {
      setState({
        status: "error",
        message: isApiError(error)
          ? error.message
          : t("assignments.error"),
      });
    }
  }, [t]);

  useEffect(() => {
    void load();
  }, [load]);

  const average = state.status === "ready" ? state.progress?.averageMastery ?? 0 : 0;

  return (
    <section>
      <header className="page-header">
        <h1>{t("assignments.title")}</h1>
        <p className="page-subtitle">{t("assignments.subtitle")}</p>
      </header>

      {state.status === "loading" ? <SpinnerBlock label={t("assignments.loading")} /> : null}

      {state.status === "error" ? (
        <div className="stack">
          <Alert variant="error">{state.message}</Alert>
          <Button variant="secondary" onClick={() => void load()}>
            {t("common.retry")}
          </Button>
        </div>
      ) : null}

      {state.status === "ready" ? (
        <>
          {state.progress ? (
            <Card title={t("assignments.progress.title")} className="assignment-progress">
              <div
                className="mastery__bar"
                role="progressbar"
                aria-label={t("assignments.progress.title")}
                aria-valuemin={0}
                aria-valuemax={100}
                aria-valuenow={Math.round(average * 100)}
              >
                <span
                  className="mastery__fill"
                  style={{ width: `${Math.round(average * 100)}%` }}
                />
              </div>
              <p className="mastery__score">
                {t("assignments.progress.value", {
                  percent: Math.round(average * 100),
                })}
              </p>
              <p className="hint">{t("assignments.progress.hint")}</p>
            </Card>
          ) : null}

          {state.assignments.length === 0 ? (
            <Card title={t("assignments.empty.title")}>
              <p>{t("assignments.empty.text")}</p>
            </Card>
          ) : (
            <ul className="assignment-list">
              {state.assignments.map((assignment) => (
                <li key={assignment.id} className="assignment-item">
                  <div className="assignment-item__head">
                    <h2 className="assignment-item__title">
                <MathText text={assignment.lessonTitle} />
              </h2>
                    <div className="assignment-item__chips">
                      <span className={`chip chip--${assignment.kind}`}>
                        {t(KIND_LABELS[assignment.kind])}
                      </span>
                      <span className={`chip chip--status-${assignment.status}`}>
                        {t(STATUS_LABELS[assignment.status])}
                      </span>
                    </div>
                  </div>
                  <p className="assignment-item__meta">
                    {assignment.dueAt
                      ? t("assignments.due", { date: formatDate(assignment.dueAt) })
                      : t("assignments.noDue")}
                  </p>
                  <Link
                    className="ui-button ui-button--primary"
                    to={`/lesson/${encodeURIComponent(assignment.lessonSlug)}?assignmentId=${encodeURIComponent(assignment.id)}&kind=${assignment.kind}`}
                  >
                    {assignment.status === "completed"
                      ? t("assignments.repeat")
                      : t("assignments.open")}
                  </Link>
                </li>
              ))}
            </ul>
          )}
        </>
      ) : null}
    </section>
  );
}
