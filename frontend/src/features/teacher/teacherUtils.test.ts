import { describe, expect, it } from "vitest";
import type {
  Assignment,
  ClassDashboardStudent,
  Submission,
} from "../../shared/api";
import {
  assignmentStatus,
  filterAssignments,
  filterStudents,
  needsAttention,
  sortAssignments,
  sortStudents,
} from "./teacherUtils";

const NOW = new Date("2026-12-03T12:00:00Z").getTime();

function student(
  id: string,
  name: string,
  mastery: number,
  attempts: number,
  lastActivityAt: string | null,
): ClassDashboardStudent {
  return {
    studentId: id,
    displayName: name,
    joinedAt: "2026-09-01T00:00:00Z",
    consentStatus: "granted",
    attemptsCount: attempts,
    masteryAvg: mastery,
    lastActivityAt,
  };
}

const students = [
  student("u-1", "Маша", 0.8, 3, "2026-12-02T12:00:00Z"),
  student("u-2", "Петя", 0.3, 1, "2026-12-03T10:00:00Z"),
  student("u-3", "Аня", 0.9, 7, "2026-11-01T12:00:00Z"),
  student("u-4", "Олег", 0.6, 0, null),
];

function assignment(
  id: string,
  dueAt: string | null,
  completed: number,
  total: number,
  kind: "classwork" | "homework" = "homework",
): Assignment {
  return {
    id,
    classId: "c-1",
    lessonId: "lesson",
    lessonSlug: "lesson",
    lessonTitle: `Урок ${id}`,
    kind,
    dueAt,
    createdAt: "2026-12-01T00:00:00Z",
    completedCount: completed,
    memberCount: total,
    status: "active",
  };
}

function submission(id: string, status: "uploaded" | "reviewed"): Submission {
  return {
    id,
    studentId: "u-1",
    studentName: "Маша",
    attemptId: "a-1",
    exerciseId: "hw-04",
    originalName: `${id}.png`,
    mime: "image/png",
    sizeBytes: 100,
    status,
    verdict: status === "reviewed" ? "accepted" : null,
    teacherComment: status === "reviewed" ? "Хорошо" : null,
    createdAt: "2026-12-02T00:00:00Z",
    reviewedAt: null,
    reviewedBy: null,
    signedUrl: "mock://file",
    expiresIn: 300,
  };
}

describe("teacherUtils", () => {
  it("определяет «требует внимания» по mastery и активности", () => {
    expect(needsAttention(students[1], NOW)).toBe(true);
    expect(needsAttention(students[2], NOW)).toBe(true);
    expect(needsAttention(students[3], NOW)).toBe(true);
    expect(needsAttention(students[0], NOW)).toBe(false);
  });

  it("фильтрует по имени без регистра", () => {
    expect(filterStudents(students, "маш").map((item) => item.studentId)).toEqual(["u-1"]);
    expect(filterStudents(students, "  ")).toHaveLength(4);
    expect(filterStudents(students, "нет такого")).toEqual([]);
  });

  it("сортирует учеников по mastery/попыткам/активности", () => {
    expect(sortStudents(students, "mastery", "asc").map((item) => item.studentId)).toEqual([
      "u-2",
      "u-4",
      "u-1",
      "u-3",
    ]);
    expect(sortStudents(students, "attempts", "desc").map((item) => item.studentId)).toEqual([
      "u-3",
      "u-1",
      "u-2",
      "u-4",
    ]);
    expect(sortStudents(students, "activity", "asc")[0].studentId).toBe("u-4");
    expect(sortStudents(students, "name", "asc")[0].displayName).toBe("Аня");
  });

  it("вычисляет клиентский статус назначения", () => {
    expect(assignmentStatus(assignment("a", null, 2, 2), NOW)).toBe("completed");
    expect(assignmentStatus(assignment("b", "2026-12-01T00:00:00Z", 0, 2), NOW)).toBe(
      "overdue",
    );
    expect(assignmentStatus(assignment("c", "2026-12-20T00:00:00Z", 1, 2), NOW)).toBe(
      "active",
    );
    expect(assignmentStatus(assignment("d", null, 0, 0), NOW)).toBe("active");
  });

  it("фильтрует и сортирует назначения по сроку", () => {
    const list = [
      assignment("later", "2026-12-20T00:00:00Z", 0, 2),
      assignment("none", null, 0, 2),
      assignment("soon", "2026-12-05T00:00:00Z", 0, 2, "classwork"),
    ];
    expect(filterAssignments(list, "classwork").map((item) => item.id)).toEqual(["soon"]);
    expect(sortAssignments(list, "asc").map((item) => item.id)).toEqual([
      "soon",
      "later",
      "none",
    ]);
    expect(sortAssignments(list, "desc").map((item) => item.id)).toEqual([
      "later",
      "soon",
      "none",
    ]);
  });

  it("фильтрует очередь по статусу", () => {
    const items = [submission("s-1", "uploaded"), submission("s-2", "reviewed")];
    expect(items.filter((item) => item.status === "uploaded")).toHaveLength(1);
  });
});
