import { useMemo, useState } from "react";
import type { ClassDashboard, ClassDashboardStudent } from "../../shared/api";
import { formatDate, useT } from "../../shared/i18n";
import {
  filterStudents,
  needsAttention,
  sortStudents,
  type SortDirection,
  type StudentSortKey,
} from "./teacherUtils";

interface OverviewTabProps {
  dashboard: ClassDashboard;
}

const SORT_OPTIONS: Array<{ value: StudentSortKey; labelKey: "teacher.overview.sort.name" | "teacher.overview.sort.mastery" | "teacher.overview.sort.attempts" | "teacher.overview.sort.activity" }> = [
  { value: "name", labelKey: "teacher.overview.sort.name" },
  { value: "mastery", labelKey: "teacher.overview.sort.mastery" },
  { value: "attempts", labelKey: "teacher.overview.sort.attempts" },
  { value: "activity", labelKey: "teacher.overview.sort.activity" },
];

function StudentRow({ student }: { student: ClassDashboardStudent }) {
  const t = useT();
  const attention = needsAttention(student);
  return (
    <>
      <th scope="row" data-label={t("teacher.students.student")}>
        {student.displayName}
        {attention ? (
          <span className="badge badge--attention" title={t("teacher.overview.attentionReason")}>
            {t("teacher.overview.attention")}
          </span>
        ) : null}
      </th>
      <td data-label={t("teacher.students.attempts")}>{student.attemptsCount}</td>
      <td data-label={t("teacher.students.mastery")}>
        {Math.round(student.masteryAvg * 100)} %
      </td>
      <td data-label={t("teacher.students.lastActivity")}>
        {student.lastActivityAt
          ? formatDate(student.lastActivityAt)
          : t("teacher.students.noActivity")}
      </td>
    </>
  );
}

/** Обзор класса: метрики, поиск, сортировка, таблица/карточки учеников. */
export function OverviewTab({ dashboard }: OverviewTabProps) {
  const t = useT();
  const [query, setQuery] = useState("");
  const [sortKey, setSortKey] = useState<StudentSortKey>("name");
  const [direction, setDirection] = useState<SortDirection>("asc");

  const students = useMemo(() => {
    return sortStudents(filterStudents(dashboard.students, query), sortKey, direction);
  }, [dashboard.students, query, sortKey, direction]);

  const attentionCount = dashboard.students.filter((student) => needsAttention(student)).length;
  const activeCount = dashboard.students.filter((student) => student.attemptsCount > 0).length;
  const empty = dashboard.students.length === 0;
  const noResults = !empty && students.length === 0;

  return (
    <div className="teacher-overview">
      <h2 className="visually-hidden">{t("teacher.tabs.overview")}</h2>

      <div className="metric-grid">
        <article className="metric-card">
          <h3>{t("teacher.metrics.students")}</h3>
          <p className="metric-card__value">
            {t("teacher.metrics.studentsValue", { count: dashboard.memberCount })}
          </p>
        </article>
        <article className="metric-card">
          <h3>{t("teacher.metrics.active")}</h3>
          <p className="metric-card__value">
            {t("teacher.metrics.activeValue", {
              active: activeCount,
              total: dashboard.memberCount,
            })}
          </p>
        </article>
        <article className="metric-card">
          <h3>{t("teacher.metrics.mastery")}</h3>
          <p className="metric-card__value">
            {t("teacher.metrics.masteryValue", {
              percent: Math.round(dashboard.averageMastery * 100),
            })}
          </p>
        </article>
        <article className="metric-card">
          <h3>{t("teacher.metrics.attention")}</h3>
          <p className="metric-card__value metric-card__value--attention">
            {t("teacher.metrics.attentionValue", { count: attentionCount })}
          </p>
        </article>
      </div>

      <div className="teacher-toolbar teacher-toolbar--wrap">
        <div className="ui-field teacher-search">
          <label className="ui-field__label" htmlFor="teacher-student-search">
            {t("teacher.overview.search")}
          </label>
          <input
            id="teacher-student-search"
            className="ui-input"
            type="search"
            value={query}
            placeholder={t("teacher.overview.searchPlaceholder")}
            onChange={(event) => setQuery(event.target.value)}
          />
        </div>

        <div className="teacher-toolbar__sort">
          <div className="ui-field">
            <label className="ui-field__label" htmlFor="teacher-student-sort">
              {t("teacher.overview.sortBy")}
            </label>
            <select
              id="teacher-student-sort"
              className="ui-input"
              value={sortKey}
              onChange={(event) => setSortKey(event.target.value as StudentSortKey)}
            >
              {SORT_OPTIONS.map((option) => (
                <option key={option.value} value={option.value}>
                  {t(option.labelKey)}
                </option>
              ))}
            </select>
          </div>
          <button
            type="button"
            className="ui-button ui-button--secondary teacher-sort-direction"
            onClick={() => setDirection((current) => (current === "asc" ? "desc" : "asc"))}
          >
            {direction === "asc"
              ? t("teacher.overview.sortAsc")
              : t("teacher.overview.sortDesc")}
          </button>
        </div>
      </div>

      {empty ? <p className="empty-state">{t("teacher.overview.empty")}</p> : null}
      {noResults ? <p className="empty-state">{t("teacher.overview.noResults")}</p> : null}

      {!empty && !noResults ? (
        <>
          <div
            className="teacher-table-wrap teacher-table-wrap--desktop"
            role="region"
            aria-label={t("teacher.students.title")}
            tabIndex={0}
          >
            <table className="teacher-table">
              <caption className="visually-hidden">{t("teacher.students.title")}</caption>
              <thead>
                <tr>
                  <th scope="col" aria-sort={sortKey === "name" ? (direction === "asc" ? "ascending" : "descending") : "none"}>
                    {t("teacher.students.student")}
                  </th>
                  <th scope="col" aria-sort={sortKey === "attempts" ? (direction === "asc" ? "ascending" : "descending") : "none"}>
                    {t("teacher.students.attempts")}
                  </th>
                  <th scope="col" aria-sort={sortKey === "mastery" ? (direction === "asc" ? "ascending" : "descending") : "none"}>
                    {t("teacher.students.mastery")}
                  </th>
                  <th scope="col" aria-sort={sortKey === "activity" ? (direction === "asc" ? "ascending" : "descending") : "none"}>
                    {t("teacher.students.lastActivity")}
                  </th>
                </tr>
              </thead>
              <tbody>
                {students.map((student) => (
                  <tr key={student.studentId}>
                    <StudentRow student={student} />
                  </tr>
                ))}
              </tbody>
            </table>
          </div>

          <ul className="student-cards" aria-label={t("teacher.students.title")}>
            {students.map((student) => {
              const attention = needsAttention(student);
              return (
                <li key={student.studentId} className="student-card">
                  <h3>
                    {student.displayName}
                    {attention ? (
                      <span className="badge badge--attention">
                        {t("teacher.overview.attention")}
                      </span>
                    ) : null}
                  </h3>
                  <dl>
                    <div>
                      <dt>{t("teacher.students.mastery")}</dt>
                      <dd>{Math.round(student.masteryAvg * 100)} %</dd>
                    </div>
                    <div>
                      <dt>{t("teacher.students.attempts")}</dt>
                      <dd>{student.attemptsCount}</dd>
                    </div>
                    <div>
                      <dt>{t("teacher.students.lastActivity")}</dt>
                      <dd>
                        {student.lastActivityAt
                          ? formatDate(student.lastActivityAt)
                          : t("teacher.students.noActivity")}
                      </dd>
                    </div>
                  </dl>
                </li>
              );
            })}
          </ul>
        </>
      ) : null}
    </div>
  );
}
