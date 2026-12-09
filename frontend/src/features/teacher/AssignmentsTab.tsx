import { useEffect, useMemo, useRef, useState } from "react";
import type { Assignment, ClassSummary, CourseLesson } from "../../shared/api";
import { formatDate, useT } from "../../shared/i18n";
import { MathText } from "../../shared/ui";
import { AssignmentForm } from "./AssignmentForm";
import {
  assignmentStatus,
  filterAssignments,
  sortAssignments,
  type AssignmentFilter,
  type SortDirection,
} from "./teacherUtils";

interface AssignmentsTabProps {
  assignments: Assignment[];
  classes: ClassSummary[];
  lessons: CourseLesson[];
  selectedClassId: string;
  onCreated(): void;
}

const STATUS_KEYS = {
  active: "teacher.assignments.status.active",
  overdue: "teacher.assignments.status.overdue",
  completed: "teacher.assignments.status.completed",
} as const;

/** Назначения: фильтр, сортировка по сроку, создание и подсветка новой строки. */
export function AssignmentsTab({
  assignments,
  classes,
  lessons,
  selectedClassId,
  onCreated,
}: AssignmentsTabProps) {
  const t = useT();
  const [kindFilter, setKindFilter] = useState<AssignmentFilter>("all");
  const [direction, setDirection] = useState<SortDirection>("asc");
  const [highlightId, setHighlightId] = useState<string | null>(null);
  const timer = useRef<number | null>(null);

  useEffect(() => {
    return () => {
      if (timer.current !== null) {
        window.clearTimeout(timer.current);
      }
    };
  }, []);

  const visible = useMemo(() => {
    return sortAssignments(filterAssignments(assignments, kindFilter), direction);
  }, [assignments, kindFilter, direction]);

  const created = (assignment: Assignment): void => {
    setHighlightId(assignment.id);
    onCreated();
    if (timer.current !== null) {
      window.clearTimeout(timer.current);
    }
    timer.current = window.setTimeout(() => setHighlightId(null), 5000);
  };

  return (
    <div className="teacher-assignments-tab">
      <h2 className="visually-hidden">{t("teacher.tabs.assignments")}</h2>

      <div className="teacher-toolbar teacher-toolbar--wrap">
        <div className="ui-field">
          <label className="ui-field__label" htmlFor="assignment-filter-kind">
            {t("teacher.assignments.filter.kind")}
          </label>
          <select
            id="assignment-filter-kind"
            className="ui-input"
            value={kindFilter}
            onChange={(event) => setKindFilter(event.target.value as AssignmentFilter)}
          >
            <option value="all">{t("teacher.assignments.filter.all")}</option>
            <option value="classwork">{t("assignments.kind.classwork")}</option>
            <option value="homework">{t("assignments.kind.homework")}</option>
          </select>
        </div>
        <div className="ui-field">
          <label className="ui-field__label" htmlFor="assignment-sort-due">
            {t("teacher.assignments.sort.due")}
          </label>
          <select
            id="assignment-sort-due"
            className="ui-input"
            value={direction}
            onChange={(event) => setDirection(event.target.value as SortDirection)}
          >
            <option value="asc">{t("teacher.assignments.sort.asc")}</option>
            <option value="desc">{t("teacher.assignments.sort.desc")}</option>
          </select>
        </div>
      </div>

      <details className="create-panel">
        <summary>{t("teacher.create.toggle")}</summary>
        {lessons.length > 0 ? (
          <AssignmentForm
            key={selectedClassId}
            classes={classes}
            lessons={lessons}
            selectedClassId={selectedClassId}
            onCreated={created}
          />
        ) : (
          <p className="hint">{t("teacher.create.error")}</p>
        )}
      </details>

      {visible.length === 0 ? (
        <p className="empty-state">
          {assignments.length === 0
            ? t("teacher.assignments.empty")
            : t("teacher.assignments.emptyFiltered")}
        </p>
      ) : (
        <div
          className="teacher-table-wrap"
          role="region"
          aria-label={t("teacher.assignments.title")}
          tabIndex={0}
        >
          <table className="teacher-table teacher-assignments-table">
            <caption className="visually-hidden">{t("teacher.assignments.title")}</caption>
            <thead>
              <tr>
                <th scope="col">{t("teacher.assignments.lesson")}</th>
                <th scope="col">{t("teacher.assignments.kindColumn")}</th>
                <th scope="col">{t("teacher.assignments.dueColumn")}</th>
                <th scope="col">{t("teacher.assignments.progressColumn")}</th>
                <th scope="col">{t("teacher.assignments.statusColumn")}</th>
              </tr>
            </thead>
            <tbody>
              {visible.map((assignment) => {
                const status = assignmentStatus(assignment);
                return (
                  <tr
                    key={assignment.id}
                    className={assignment.id === highlightId ? "assignment-row--new" : undefined}
                    data-highlighted={assignment.id === highlightId || undefined}
                  >
                    <th scope="row">
                      <MathText text={assignment.lessonTitle} />
                    </th>
                    <td>
                      {assignment.kind === "homework"
                        ? t("assignments.kind.homework")
                        : t("assignments.kind.classwork")}
                    </td>
                    <td>
                      {assignment.dueAt
                        ? formatDate(assignment.dueAt)
                        : t("teacher.assignments.noDue")}
                    </td>
                    <td>
                      {t("teacher.assignments.progressValue", {
                        done: assignment.completedCount,
                        total: assignment.memberCount,
                      })}
                    </td>
                    <td>
                      <span className={`badge badge--status-${status}`}>
                        {t(STATUS_KEYS[status])}
                      </span>
                    </td>
                  </tr>
                );
              })}
            </tbody>
          </table>
        </div>
      )}
    </div>
  );
}
