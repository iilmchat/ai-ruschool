import { useCallback, useEffect, useMemo, useState } from "react";
import { useSearchParams } from "react-router-dom";
import { api, type CourseSummary } from "../../shared/api";
import { useT } from "../../shared/i18n";
import { Alert, Button, EmptyState, SpinnerBlock } from "../../shared/ui";
import { errorText } from "../auth/errors";
import { CourseCard } from "./CourseCard";
import {
  countCourses,
  courseLevelFilterKey,
  filterCourses,
  parseCourseLevelFilter,
  type CourseLevelFilter,
} from "./courseUtils";
import "./catalog.css";

const FILTERS: CourseLevelFilter[] = ["all", "base", "advanced"];

/** Каталог курсов: уровень в URL, счётчики и раздельные base/advanced. */
export function CatalogPage() {
  const t = useT();
  const [searchParams, setSearchParams] = useSearchParams();
  const filter = parseCourseLevelFilter(searchParams.get("level"));
  const [courses, setCourses] = useState<CourseSummary[] | null>(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  const load = useCallback(async () => {
    setLoading(true);
    setError(null);
    try {
      setCourses(await api.listCourses());
    } catch (loadError) {
      setError(errorText(loadError, t, "catalog.error"));
    } finally {
      setLoading(false);
    }
  }, [t]);

  useEffect(() => {
    void load();
  }, [load]);

  const counts = useMemo(() => countCourses(courses ?? []), [courses]);
  const visible = useMemo(() => filterCourses(courses ?? [], filter), [courses, filter]);
  const baseCourses = useMemo(
    () => visible.filter((course) => course.level === "base"),
    [visible],
  );
  const advancedCourses = useMemo(
    () => visible.filter((course) => course.level === "advanced"),
    [visible],
  );

  const setFilter = (next: CourseLevelFilter): void => {
    const params = new URLSearchParams(searchParams);
    if (next === "all") {
      params.delete("level");
    } else {
      params.set("level", next);
    }
    setSearchParams(params);
  };

  return (
    <section className="catalog-page">
      <header className="page-header">
        <h1>{t("catalog.title")}</h1>
        <p className="page-subtitle">{t("catalog.subtitle")}</p>
      </header>

      <div className="catalog-filters" role="group" aria-label={t("catalog.filter.label")}>
        {FILTERS.map((item) => {
          const label = t(courseLevelFilterKey(item));
          const selected = filter === item;
          return (
            <button
              key={item}
              type="button"
              className={`catalog-chip ${selected ? "catalog-chip--active" : ""}`}
              aria-pressed={selected}
              onClick={() => setFilter(item)}
            >
              <span>{label}</span>{" "}
              <span className="catalog-chip__count">{counts[item]}</span>
            </button>
          );
        })}
      </div>

      {error ? (
        <div className="stack">
          <Alert variant="error">{error}</Alert>
          <Button variant="secondary" onClick={() => void load()}>
            {t("common.retry")}
          </Button>
        </div>
      ) : null}

      {loading && courses === null ? <SpinnerBlock label={t("catalog.loading")} /> : null}

      {!loading && !error && courses && visible.length === 0 ? (
        <EmptyState title={t("catalog.empty")} />
      ) : null}

      {baseCourses.length > 0 ? (
        <section className="catalog-section" aria-labelledby="catalog-base-title">
          <h2 id="catalog-base-title">{t("catalog.section.base")}</h2>
          <ul className="course-grid">
            {baseCourses.map((course) => (
              <CourseCard key={course.id} course={course} filter={filter} />
            ))}
          </ul>
        </section>
      ) : null}

      {advancedCourses.length > 0 ? (
        <section className="catalog-section" aria-labelledby="catalog-advanced-title">
          <h2 id="catalog-advanced-title">{t("catalog.section.advanced")}</h2>
          <ul className="course-grid">
            {advancedCourses.map((course) => (
              <CourseCard key={course.id} course={course} filter={filter} />
            ))}
          </ul>
        </section>
      ) : null}
    </section>
  );
}
