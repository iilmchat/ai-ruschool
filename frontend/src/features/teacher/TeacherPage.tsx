import { useCallback, useEffect, useState, type ReactNode } from "react";
import {
  api,
  type Assignment,
  type ClassDashboard,
  type ClassSummary,
  type CourseLesson,
  type Submission,
} from "../../shared/api";
import { useT } from "../../shared/i18n";
import { Alert, Button, Card, SpinnerBlock } from "../../shared/ui";
import { errorText } from "../auth/errors";
import { AssignmentsTab } from "./AssignmentsTab";
import { OverviewTab } from "./OverviewTab";
import { ReviewTab } from "./ReviewTab";
import { TeacherTabs, type TeacherTab } from "./TeacherTabs";
import "./teacher.css";

/**
 * Кабинет учителя 2.0: обзор класса, назначения и очередь ревью в
 * доступных табах; данные S-05/S-06, API не меняется.
 */
export function TeacherPage() {
  const t = useT();
  const [classes, setClasses] = useState<ClassSummary[] | null>(null);
  const [selectedId, setSelectedId] = useState("");
  const [lessons, setLessons] = useState<CourseLesson[]>([]);
  const [dashboard, setDashboard] = useState<ClassDashboard | null>(null);
  const [assignments, setAssignments] = useState<Assignment[]>([]);
  const [uploaded, setUploaded] = useState<Submission[] | null>(null);
  const [reviewed, setReviewed] = useState<Submission[] | null>(null);
  const [activeTab, setActiveTab] = useState<TeacherTab>("overview");
  const [error, setError] = useState<string | null>(null);
  const [classError, setClassError] = useState<string | null>(null);
  const [queueError, setQueueError] = useState(false);
  const [classLoading, setClassLoading] = useState(false);
  const [queueLoading, setQueueLoading] = useState(true);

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

  const loadQueues = useCallback(async () => {
    setQueueLoading(true);
    setQueueError(false);
    try {
      const [pending, done] = await Promise.all([
        api.listSubmissions("uploaded"),
        api.listSubmissions("reviewed"),
      ]);
      setUploaded(pending.items);
      setReviewed(done.items);
    } catch {
      setQueueError(true);
    } finally {
      setQueueLoading(false);
    }
  }, []);

  const loadClassData = useCallback(
    async (classId: string) => {
      setClassLoading(true);
      setClassError(null);
      setDashboard(null);
      setAssignments([]);
      try {
        const [dashboardData, assignmentList] = await Promise.all([
          api.getClassDashboard(classId),
          api.listClassAssignments(classId),
        ]);
        setDashboard(dashboardData);
        setAssignments(assignmentList);
      } catch (loadError) {
        setClassError(errorText(loadError, t, "teacher.error"));
      } finally {
        setClassLoading(false);
      }
    },
    [t],
  );

  useEffect(() => {
    void loadClasses();
    void loadQueues();
  }, [loadClasses, loadQueues]);

  useEffect(() => {
    if (selectedId) {
      void loadClassData(selectedId);
    }
  }, [selectedId, loadClassData]);

  const retryAll = (): void => {
    setError(null);
    void loadClasses();
    void loadQueues();
    if (selectedId) {
      void loadClassData(selectedId);
    }
  };

  const onCreated = (): void => {
    if (selectedId) {
      void loadClassData(selectedId);
    }
  };

  const classesCount = classes?.length ?? 0;
  const selectedClass = classes?.find((cls) => cls.id === selectedId) ?? null;
  const counts = {
    overview: dashboard?.memberCount ?? selectedClass?.memberCount ?? 0,
    assignments: assignments.length,
    review: uploaded?.length ?? 0,
  };

  const classPanel = (content: ReactNode): ReactNode => {
    if (classError) {
      return (
        <div className="stack">
          <Alert variant="error">{classError}</Alert>
          <Button variant="secondary" onClick={() => selectedId && void loadClassData(selectedId)}>
            {t("teacher.retry")}
          </Button>
        </div>
      );
    }
    if (classLoading && content === null) {
      return <SpinnerBlock label={t("common.loading")} />;
    }
    return (
      <>
        {classLoading ? (
          <div className="teacher-inline-loading">
            <SpinnerBlock label={t("common.loading")} />
          </div>
        ) : null}
        {content}
      </>
    );
  };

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
            <button className="ui-button ui-button--secondary" onClick={retryAll}>
              {t("teacher.retry")}
            </button>
          </div>
        </Alert>
      ) : null}

      {classes && classesCount === 0 ? (
        <Card title={t("teacher.empty.title")}>
          <p>{t("teacher.empty.text")}</p>
        </Card>
      ) : null}

      {classes && classesCount > 0 ? (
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

          <TeacherTabs active={activeTab} onChange={setActiveTab} counts={counts} />

          <div
            id="teacher-panel-overview"
            role="tabpanel"
            aria-labelledby="teacher-tab-overview"
            className="teacher-panel"
            hidden={activeTab !== "overview"}
          >
            {activeTab === "overview"
              ? classPanel(dashboard ? <OverviewTab dashboard={dashboard} /> : null)
              : null}
          </div>

          <div
            id="teacher-panel-assignments"
            role="tabpanel"
            aria-labelledby="teacher-tab-assignments"
            className="teacher-panel"
            hidden={activeTab !== "assignments"}
          >
            {activeTab === "assignments"
              ? classPanel(
                  <AssignmentsTab
                    assignments={assignments}
                    classes={classes}
                    lessons={lessons}
                    selectedClassId={selectedId}
                    onCreated={onCreated}
                  />,
                )
              : null}
          </div>

          <div
            id="teacher-panel-review"
            role="tabpanel"
            aria-labelledby="teacher-tab-review"
            className="teacher-panel"
            hidden={activeTab !== "review"}
          >
            {activeTab === "review" ? (
              <ReviewTab
                uploaded={uploaded ?? []}
                reviewed={reviewed ?? []}
                loading={queueLoading}
                error={queueError}
                onRetry={() => void loadQueues()}
                onReviewed={loadQueues}
              />
            ) : null}
          </div>
        </>
      ) : null}
    </section>
  );
}
