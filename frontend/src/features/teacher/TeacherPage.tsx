import { useCallback, useEffect, useState } from "react";
import {
  api,
  type Assignment,
  type ClassDashboard,
  type ClassSummary,
  type CourseLesson,
  type Submission,
} from "../../shared/api";
import { formatDate, useT } from "../../shared/i18n";
import { Alert, Card, SpinnerBlock } from "../../shared/ui";
import { errorText } from "../auth/errors";
import { AssignmentForm } from "./AssignmentForm";
import { ReviewCard } from "./ReviewCard";
import "./teacher.css";

/**
 * Кабинет учителя на реальном API S-05/S-06: класс, дашборд, назначения,
 * очередь ручных работ и ревью по подписанной ссылке.
 */
export function TeacherPage() {
  const t = useT();
  const [classes, setClasses] = useState<ClassSummary[] | null>(null);
  const [selectedId, setSelectedId] = useState<string>("");
  const [dashboard, setDashboard] = useState<ClassDashboard | null>(null);
  const [assignments, setAssignments] = useState<Assignment[]>([]);
  const [lessons, setLessons] = useState<CourseLesson[]>([]);
  const [queue, setQueue] = useState<Submission[] | null>(null);
  const [error, setError] = useState<string | null>(null);
  const [classLoading, setClassLoading] = useState(false);
  const [reviewed, setReviewed] = useState(false);

  const loadClasses = useCallback(async () => {
    setError(null);
    try {
      const [classList, courseList] = await Promise.all([
        api.listClasses(),
        api.listCourses(),
      ]);
      const details = await Promise.all(courseList.map((course) => api.getCourse(course.id)));
      setLessons(details.flatMap((course) => course.units.flatMap((unit) => unit.lessons)));
      setClasses(classList);
      setSelectedId((current) => current || classList[0]?.id || "");
    } catch (loadError) {
      setError(errorText(loadError, t, "teacher.error"));
    }
  }, [t]);

  const loadQueue = useCallback(async () => {
    try {
      const data = await api.listSubmissions("uploaded");
      setQueue(data.items);
    } catch {
      setQueue(null);
    }
  }, []);

  useEffect(() => {
    void loadClasses();
    void loadQueue();
  }, [loadClasses, loadQueue]);

  const loadClassData = useCallback(async (classId: string) => {
    setClassLoading(true);
    try {
      const [dashboardData, assignmentList] = await Promise.all([
        api.getClassDashboard(classId),
        api.listClassAssignments(classId),
      ]);
      setDashboard(dashboardData);
      setAssignments(assignmentList);
    } catch (loadError) {
      setError(errorText(loadError, t, "teacher.error"));
    } finally {
      setClassLoading(false);
    }
  }, [t]);

  useEffect(() => {
    if (selectedId) {
      void loadClassData(selectedId);
    }
  }, [selectedId, loadClassData]);

  const onCreated = (): void => {
    if (selectedId) {
      void loadClassData(selectedId);
    }
  };

  const onReviewed = (): void => {
    setReviewed(true);
    void loadQueue();
  };

  const selectedClass = classes?.find((cls) => cls.id === selectedId) ?? null;

  return (
    <section className="teacher-page">
      <header className="page-header">
        <h1>{t("teacher.title")}</h1>
        <p className="page-subtitle">{t("teacher.subtitle")}</p>
      </header>

      {classes === null && !error ? <SpinnerBlock label={t("teacher.loading")} /> : null}

      {error ? (
        <Alert variant="error">
          {error}
          <div className="teacher-error__action">
            <button className="ui-button ui-button--secondary" onClick={() => void loadClasses()}>
              {t("teacher.retry")}
            </button>
          </div>
        </Alert>
      ) : null}

      {classes && classes.length === 0 ? (
        <Card title={t("teacher.empty.title")}>
          <p>{t("teacher.empty.text")}</p>
        </Card>
      ) : null}

      {classes && classes.length > 0 ? (
        <>
          <div className="teacher-toolbar">
            <div className="ui-field teacher-toolbar__select">
              <label className="ui-field__label" htmlFor="teacher-class">
                {t("teacher.class.select")}
              </label>
              <select
                id="teacher-class"
                className="ui-input"
                value={selectedId}
                onChange={(event) => setSelectedId(event.target.value)}
              >
                {classes.map((cls) => (
                  <option key={cls.id} value={cls.id}>
                    {cls.name}
                  </option>
                ))}
              </select>
            </div>
            {selectedClass?.inviteCode ? (
              <p className="invite">
                <span className="muted">{t("teacher.class.invite")}: </span>
                <code className="invite__code">{selectedClass.inviteCode}</code>
              </p>
            ) : null}
          </div>

          {classLoading ? <SpinnerBlock label={t("common.loading")} /> : null}

          {dashboard ? (
            <Card title={t("teacher.dashboard.title")} className="teacher-dashboard">
              <div className="teacher-stats">
                <span>{t("teacher.dashboard.members", { count: dashboard.memberCount })}</span>
                <span>
                  {t("teacher.dashboard.consents", {
                    granted: dashboard.consentsGranted,
                    pending: dashboard.consentsPending,
                  })}
                </span>
                <span>
                  {t("teacher.dashboard.assignments", { count: dashboard.assignmentsCount })}
                </span>
                <span>
                  {t("teacher.dashboard.mastery", {
                    percent: Math.round(dashboard.averageMastery * 100),
                  })}
                </span>
                <span>
                  {t("teacher.dashboard.active", { count: dashboard.activeStudents })}
                </span>
              </div>

              {dashboard.students.length > 0 ? (
                <div
                  className="teacher-table-wrap"
                  role="region"
                  aria-label={t("teacher.students.title")}
                  tabIndex={0}
                >
                  <table className="teacher-table">
                    <caption className="visually-hidden">
                      {t("teacher.students.title")}
                    </caption>
                    <thead>
                      <tr>
                        <th scope="col">{t("teacher.students.student")}</th>
                        <th scope="col">{t("teacher.students.attempts")}</th>
                        <th scope="col">{t("teacher.students.mastery")}</th>
                        <th scope="col">{t("teacher.students.lastActivity")}</th>
                      </tr>
                    </thead>
                    <tbody>
                      {dashboard.students.map((student) => (
                        <tr key={student.studentId}>
                          <th scope="row">{student.displayName}</th>
                          <td>{student.attemptsCount}</td>
                          <td>{Math.round(student.masteryAvg * 100)} %</td>
                          <td>
                            {student.lastActivityAt
                              ? formatDate(student.lastActivityAt)
                              : t("teacher.students.noActivity")}
                          </td>
                        </tr>
                      ))}
                    </tbody>
                  </table>
                </div>
              ) : null}
            </Card>
          ) : null}

          <div className="teacher-grid">
            <Card title={t("teacher.create.title")}>
              {lessons.length > 0 ? (
                <AssignmentForm
                  key={selectedId}
                  classes={classes}
                  lessons={lessons}
                  onCreated={onCreated}
                />
              ) : (
                <p className="hint">{t("teacher.create.error")}</p>
              )}
            </Card>

            <Card title={t("teacher.assignments.title")}>
              {assignments.length === 0 ? (
                <p>{t("teacher.assignments.empty")}</p>
              ) : (
                <ul className="teacher-assignments">
                  {assignments.map((assignment) => (
                    <li key={assignment.id} className="teacher-assignments__item">
                      <h3 className="teacher-assignments__title">{assignment.lessonTitle}</h3>
                      <p className="hint">
                        {assignment.kind === "homework"
                          ? t("assignments.kind.homework")
                          : t("assignments.kind.classwork")}{" "}
                        ·{" "}
                        {assignment.dueAt
                          ? t("teacher.assignments.due", {
                              date: formatDate(assignment.dueAt),
                            })
                          : t("teacher.assignments.noDue")}
                      </p>
                      <p className="hint">
                        {t("teacher.assignments.completed", {
                          done: assignment.completedCount,
                          total: assignment.memberCount,
                        })}
                      </p>
                    </li>
                  ))}
                </ul>
              )}
            </Card>
          </div>
        </>
      ) : null}

      <section className="teacher-review" aria-labelledby="teacher-review-title">
        <h2 id="teacher-review-title">{t("teacher.review.title")}</h2>
        <p className="page-subtitle">{t("teacher.review.subtitle")}</p>

        {reviewed ? <Alert variant="success">{t("teacher.review.success")}</Alert> : null}

        {queue === null ? (
          <SpinnerBlock label={t("teacher.review.loading")} />
        ) : queue.length === 0 ? (
          <Card>
            <p>{t("teacher.review.empty")}</p>
          </Card>
        ) : (
          <div className="review-list">
            {queue.map((submission) => (
              <ReviewCard
                key={submission.id}
                submission={submission}
                onReviewed={onReviewed}
              />
            ))}
          </div>
        )}
      </section>
    </section>
  );
}
