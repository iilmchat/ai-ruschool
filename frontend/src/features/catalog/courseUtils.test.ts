import { describe, expect, it } from "vitest";
import type { CourseSummary } from "../../shared/api";
import {
  countCourses,
  filterCourses,
  parseCourseLevelFilter,
} from "./courseUtils";

function course(id: string, level: CourseSummary["level"]): CourseSummary {
  return {
    id,
    subject: "math",
    grade: 7,
    level,
    version: "v1",
    title: `Курс ${id}`,
    unitsCount: 1,
    lessonsCount: level === "advanced" ? 5 : 1,
  };
}

const base = Array.from({ length: 29 }, (_, index) =>
  course(`base-${index + 1}`, "base"),
);
const advanced = course("advanced-1", "advanced");
const courses = [...base, advanced];

describe("courseUtils", () => {
  it("фильтрует уровни и считает 30/29/1", () => {
    expect(filterCourses(courses, "all")).toHaveLength(30);
    expect(filterCourses(courses, "base")).toHaveLength(29);
    expect(filterCourses(courses, "advanced")).toHaveLength(1);
    expect(filterCourses(courses, "advanced")[0].id).toBe("advanced-1");
    expect(countCourses(courses)).toEqual({ all: 30, base: 29, advanced: 1 });
  });

  it("читает уровень из query и игнорирует мусор", () => {
    expect(parseCourseLevelFilter("advanced")).toBe("advanced");
    expect(parseCourseLevelFilter("base")).toBe("base");
    expect(parseCourseLevelFilter("all")).toBe("all");
    expect(parseCourseLevelFilter(null)).toBe("all");
    expect(parseCourseLevelFilter("bogus")).toBe("all");
  });
});
