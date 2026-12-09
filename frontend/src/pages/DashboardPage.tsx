import { useCallback, useEffect, useState } from "react";
import { Link } from "react-router-dom";
import { api, type Assignment, type Progress } from "../shared/api";
import { formatDate, useT, type TranslationKey } from "../shared/i18n";
import {
  Alert,
  Button,
  Card,
  EmptyState,
  MathText,
  ProgressBar,
  SpinnerBlock,
  StatusBadge,
} from "../shared/ui";
import { DEMO_LESSON_ID } from "../features/lesson";
import { useAuth } from "../features/auth";
import { errorText } from "../features/auth/errors";
import {
  chooseContinueTarget,
  summarizeProgress,
  upcomingAssignments,
  type ContinueTarget,
} from "../features/progress/progressUtils";

type StudentState =
  | { status: "loading" }
  | { status: "error"; message: string }
  | { status: "ready"; progress: Progress; assignments: Assignment[] };

const STATUS_VARIANT = {
  pending: "info",
  completed: "success",
  overdue: "danger",
  active: "info",
} as const;

const STATUS_LABEL: Record<Assignment["status"], TranslationKey> = {
  pending: "assignments.status.pending",
  completed: "assignments.status.completed",
  overdue: "assignments.status.overdue",
  active: "assignments.status.active",
};

function assignmentHref(assignment: Assignment): string {
  return `/lesson/${encodeURIComponent(assignment.lessonSlug)}?assignmentId=${encodeURIComponent(
    assignment.id,
  )}&kind=${assignment.kind}`;
}

function ContinueCard({ target }: { target: ContinueTarget | null }) {
  const t = useT();
  const href =
    target?.kind === "lesson"
      ? `/lesson/${encodeURIComponent(target.lessonSlug)}`
      : target?.kind === "assignment"
        ? assignmentHref(target.assignment)
        : `/lesson/${DEMO_LESSON_ID}`;
  const title =
    target?.kind === "lesson"
      ? t("dashboard.student.continueLesson", { title: target.title })
      : target?.kind === "assignment"
        ? t("dashboard.student.continueAssignment", {
            title: target.assignment.lessonTitle,
          })
        : t("dashboard.student.continueFallback");

  return (
    <Card
      title={t("dashboard.continue.title")}
      actions={
        <Link className="ui-button ui-button--primary" to={href}>
          {target ? t("dashboard.student.continueAction") : t("dashboard.student.startAction")}
        </Link>
      }
    >
      <p>
        <MathText text={title} />
      </p>
      {target ? null : <p className="muted">{t("dashboard.student.continueFallbackText")}</p>}
    </Card>
  );
}

function StudentDashboard() {
  const t = useT();
  const [state, setState] = useState<StudentState>({ status: "loading" });

  const load = useCallback(async () => {
    setState({ status: "loading" });
    try {
      const [progress, assignments] = await Promise.all([
        api.getMyProgress(),
        api.listMyAssignments(),
      ]);
      setState({ status: "ready", progress, assignments });
    } catch (error) {
      setState({
        status: "error",
        message: errorText(error, t, "dashboard.error"),
      });
    }
  }, [t]);

  useEffect(() => {
    void load();
  }, [load]);

  if (state.status === "loading") {
    return <SpinnerBlock label={t("dashboard.loading")} />;
  }

  if (state.status === "error") {
    return (
      <div className="stack">
        <Alert variant="error">{state.message}</Alert>
        <div className="hero__actions">
          <Button variant="secondary" onClick={() => void load()}>
            {t("common.retry")}
          </Button>
          <Link className="ui-button ui-button--primary" to={`/lesson/${DEMO_LESSON_ID}`}>
            {t("dashboard.student.startAction")}
          </Link>
        </div>
      </div>
    );
  }

  const { progress, assignments } = state;
  const target = chooseContinueTarget(progress.items, assignments);
  const summary = summarizeProgress(progress.items);
  const upcoming = upcomingAssignments(assignments, 3);
  const average = Math.round((progress.averageMastery ?? summary.averageMastery) * 100);

  return (
    <div className="student-dashboard">
      <ContinueCard target={target} />

      <div className="dashboard-grid">
        <Card
          title={t("dashboard.upcoming.title")}
          actions={
            <Link className="ui-button ui-button--secondary" to="/homework">
              {t("dashboard.upcoming.more")}
            </Link>
          }
        >
          {upcoming.length === 0 ? (
            <EmptyState title={t("dashboard.upcoming.empty")} />
          ) : (
            <ul className="upcoming-list">
              {upcoming.map((assignment) => (
                <li key={assignment.id} className="upcoming-item">
                  <Link to={assignmentHref(assignment)}>
                    <MathText text={assignment.lessonTitle} />
                  </Link>
                  <div className="upcoming-item__meta">
                    <span>
                      {assignment.dueAt
                        ? t("dashboard.upcoming.due", {
                            date: formatDate(assignment.dueAt),
                          })
                        : t("dashboard.upcoming.noDue")}
                    </span>
                    <StatusBadge variant={STATUS_VARIANT[assignment.status]}>
                      {t(STATUS_LABEL[assignment.status])}
                    </StatusBadge>
                  </div>
                </li>
              ))}
            </ul>
          )}
        </Card>

        <Card
          title={t("dashboard.progress.title")}
          actions={
            <Link className="ui-button ui-button--secondary" to="/progress">
              {t("dashboard.progress.open")}
            </Link>
          }
        >
          <p className="dashboard-progress__value">
            {t("dashboard.progress.average", { percent: average })}
          </p>
          <ProgressBar
            value={average}
            label={t("dashboard.progress.title")}
            valueText={t("dashboard.progress.average", { percent: average })}
          />
          <p className="muted">
            {t("dashboard.progress.lessons", { count: progress.items.length })}
          </p>
        </Card>
      </div>
    </div>
  );
}

/** Дашборд роли: ученику — реальный прогресс и задания, остальным — карточки. */
export function DashboardPage() {
  const t = useT();
  const { user } = useAuth();

  const leadKey: TranslationKey =
    user?.role === "teacher"
      ? "dashboard.teacherLead"
      : user?.role === "parent"
        ? "dashboard.parentLead"
        : "dashboard.studentLead";
  const isTeacher = user?.role === "teacher" || user?.role === "admin";
  const isStudent = user?.role === "student";

  return (
    <section>
      <header className="page-header dashboard-header">
        <div>
          <h1>{t("dashboard.title")}</h1>
          {user ? (
            <p className="page-subtitle">
              {t("user.greeting", { name: user.displayName })} {t(leadKey)}
            </p>
          ) : (
            <p className="page-subtitle">{t(leadKey)}</p>
          )}
        </div>
        {user ? (
          <Link className="ui-button ui-button--secondary" to="/catalog">
            {t("nav.catalog")}
          </Link>
        ) : null}
      </header>

      {isStudent ? <StudentDashboard /> : null}

      {!isStudent ? (
        <div className="card-grid">
          <Card
            title={t("dashboard.continue.title")}
            actions={
              <Link className="ui-button ui-button--primary" to={`/lesson/${DEMO_LESSON_ID}`}>
                {t("dashboard.continue.action")}
              </Link>
            }
          >
            <p>{t("dashboard.continue.text")}</p>
          </Card>

          {isTeacher ? (
            <Card
              title={t("dashboard.teacher.title")}
              actions={
                <Link className="ui-button ui-button--secondary" to="/teacher">
                  {t("dashboard.teacher.action")}
                </Link>
              }
            >
              <p>{t("dashboard.teacher.text")}</p>
            </Card>
          ) : null}

          <Card title={t("dashboard.progress.title")}>
            <p>{t("dashboard.progress.text")}</p>
            <p className="muted">{t("dashboard.empty")}</p>
          </Card>
        </div>
      ) : null}
    </section>
  );
}
