import type { CourseLevel, CourseSummary } from "../../shared/api";
import type { TranslationKey } from "../../shared/i18n";

export type CourseLevelFilter = "all" | CourseLevel;

export function parseCourseLevelFilter(value: string | null): CourseLevelFilter {
  return value === "base" || value === "advanced" ? value : "all";
}

export function filterCourses(
  courses: CourseSummary[],
  filter: CourseLevelFilter,
): CourseSummary[] {
  if (filter === "all") {
    return courses;
  }
  return courses.filter((course) => course.level === filter);
}

export function countCourses(courses: CourseSummary[]): {
  all: number;
  base: number;
  advanced: number;
} {
  return {
    all: courses.length,
    base: courses.filter((course) => course.level === "base").length,
    advanced: courses.filter((course) => course.level === "advanced").length,
  };
}

export function courseLevelLabelKey(level: CourseLevel): TranslationKey {
  return level === "advanced" ? "catalog.level.advanced" : "catalog.level.base";
}

export function courseLevelFilterKey(filter: CourseLevelFilter): TranslationKey {
  if (filter === "advanced") {
    return "catalog.filter.advanced";
  }
  if (filter === "base") {
    return "catalog.filter.base";
  }
  return "catalog.filter.all";
}
