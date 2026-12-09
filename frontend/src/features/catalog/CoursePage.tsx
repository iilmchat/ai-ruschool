import { useCallback, useEffect, useState } from "react";
import { Link, useLocation, useParams } from "react-router-dom";
import { api, type CourseDetail } from "../../shared/api";
import { useT } from "../../shared/i18n";
import { Alert, Button, MathText, SpinnerBlock } from "../../shared/ui";
import { errorText } from "../auth/errors";
import { CourseLevelBadge } from "./CourseLevelBadge";
import { parseCourseLevelFilter } from "./courseUtils";
import "./catalog.css";

type CourseState =
  | { status: "loading" }
  | { status: "error"; message: string }
  | { status: "ready"; course: CourseDetail };

function catalogHref(level: "all" | "base" | "advanced"): string {
  return level === "all" ? "/catalog" : `/catalog?level=${level}`;
}

/** Страница курса: уровень в заголовке, модули и уроки с бейджами. */
export function CoursePage() {
  const t = useT();
  const { courseId = "" } = useParams();
  const location = useLocation();
  const [state, setState] = useState<CourseState>({ status: "loading" });

  const load = useCallback(async () => {
    setState({ status: "loading" });
    try {
      const course = await api.getCourse(courseId);
      setState({ status: "ready", course });
    } catch (loadError) {
      setState({
        status: "error",
        message: errorText(loadError, t, "course.error"),
      });
    }
  }, [courseId, t]);

  useEffect(() => {
    void load();
  }, [load]);

  const fromLevel =
    state.status === "ready"
      ? parseCourseLevelFilter(
          (location.state as { level?: string } | null)?.level ?? state.course.level,
        )
      : "all";

  return (
    <section className="course-page">
      <Link className="course-back" to={catalogHref(fromLevel)}>
        ← {t("course.back")}
      </Link>

      {state.status === "loading" ? <SpinnerBlock label={t("course.loading")} /> : null}

      {state.status === "error" ? (
        <div className="stack">
          <Alert variant="error">{state.message}</Alert>
          <div className="course-error-actions">
            <Button variant="secondary" onClick={() => void load()}>
              {t("common.retry")}
            </Button>
            <Link className="ui-button ui-button--secondary" to="/catalog">
              {t("course.back")}
            </Link>
          </div>
        </div>
      ) : null}

      {state.status === "ready" ? (
        <>
          <header className="page-header course-header">
            <div className="course-header__title">
              <h1>{state.course.title}</h1>
              <CourseLevelBadge level={state.course.level} />
            </div>
            <p className="page-subtitle">
              {t("catalog.card.meta", {
                units: state.course.units.length,
                lessons: state.course.units.reduce(
                  (sum, unit) => sum + unit.lessons.length,
                  0,
                ),
              })}
            </p>
          </header>

          <div className="course-units">
            {state.course.units.map((unit) => (
              <section key={unit.id} className="course-unit" aria-labelledby={`unit-${unit.id}`}>
                <h2 id={`unit-${unit.id}`}>{unit.title}</h2>
                <h3>{t("course.lessons")}</h3>
                <ul className="course-lessons">
                  {unit.lessons.map((lesson) => (
                    <li key={lesson.id}>
                      <Link
                        className="course-lesson"
                        to={`/lesson/${encodeURIComponent(lesson.slug)}`}
                      >
                        <span>
                          <MathText text={lesson.title} />
                        </span>
                        <CourseLevelBadge
                          level={state.course.level}
                          className="course-lesson__level"
                        />
                      </Link>
                    </li>
                  ))}
                </ul>
              </section>
            ))}
          </div>
        </>
      ) : null}
    </section>
  );
}
