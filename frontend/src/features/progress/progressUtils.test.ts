import { describe, expect, it } from "vitest";
import type { Assignment, ProgressItem } from "../../shared/api";
import {
  chooseContinueTarget,
  filterProgress,
  isMastered,
  MASTERY_MASTERED_THRESHOLD,
  progressStatus,
  sortByRecentActivity,
  summarizeProgress,
  upcomingAssignments,
} from "./progressUtils";

const items: ProgressItem[] = [
  {
    lessonId: "math-1",
    lessonSlug: "math-g1-u1-l01",
    lessonTitle: "Счёт от 1 до 10",
    mastery: 0.85,
    attemptsCount: 2,
    lastActivityAt: "2026-12-03T10:00:00Z",
  },
  {
    lessonId: "rus-1",
    lessonSlug: "rus-g1-u1-l01",
    lessonTitle: "Звуки и буквы",
    mastery: 0.4,
    attemptsCount: 1,
    lastActivityAt: "2026-12-02T10:00:00Z",
  },
  {
    lessonId: "math-2",
    lessonSlug: "math-g1-u1-l02",
    lessonTitle: "Числа до 20",
    mastery: 0.79,
    attemptsCount: 3,
    lastActivityAt: "2026-12-01T10:00:00Z",
  },
];

function assignment(
  id: string,
  dueAt: string | null,
  status: Assignment["status"] = "pending",
): Assignment {
  return {
    id,
    classId: "c-1",
    lessonId: "l-1",
    lessonSlug: "math-g1-u1-l01",
    lessonTitle: `Урок ${id}`,
    kind: "homework",
    dueAt,
    createdAt: "2026-12-01T00:00:00Z",
    completedCount: 0,
    memberCount: 2,
    status,
  };
}

describe("progressUtils", () => {
  it("mastery ≥ 0.8 — освоено, иначе в процессе", () => {
    expect(MASTERY_MASTERED_THRESHOLD).toBe(0.8);
    expect(progressStatus(MASTERY_MASTERED_THRESHOLD)).toBe("mastered");
    expect(isMastered(MASTERY_MASTERED_THRESHOLD)).toBe(true);
    expect(progressStatus(0.79)).toBe("in_progress");
    expect(isMastered(0.5)).toBe(false);
  });

  it("фильтрует math-/rus-/lit- по slug", () => {
    const lit: ProgressItem = {
      lessonId: "lit-1",
      lessonSlug: "lit-g1-u1-l01",
      lessonTitle: "Сказки",
      mastery: 0.9,
      attemptsCount: 1,
      lastActivityAt: "2026-12-04T10:00:00Z",
    };
    expect(filterProgress([...items, lit], "math").map((item) => item.lessonId)).toEqual([
      "math-1",
      "math-2",
    ]);
    expect(filterProgress([...items, lit], "russian").map((item) => item.lessonId)).toEqual([
      "rus-1",
    ]);
    expect(filterProgress([...items, lit], "literature").map((item) => item.lessonId)).toEqual([
      "lit-1",
    ]);
    expect(filterProgress([...items, lit], "all")).toHaveLength(4);
  });

  it("сортирует по недавней активности", () => {
    expect(sortByRecentActivity(items).map((item) => item.lessonId)).toEqual([
      "math-1",
      "rus-1",
      "math-2",
    ]);
  });

  it("считает сводку", () => {
    const summary = summarizeProgress(items);
    expect(summary.averageMastery).toBeCloseTo((0.85 + 0.4 + 0.79) / 3);
    expect(summary.mastered).toBe(1);
    expect(summary.inProgress).toBe(2);
    expect(summary.lastActivityAt).toBe("2026-12-03T10:00:00Z");
    expect(summarizeProgress([])).toEqual({
      averageMastery: 0,
      inProgress: 0,
      mastered: 0,
      lastActivityAt: null,
    });
  });

  it("продолжает последний урок, иначе ближайшее назначение", () => {
    expect(chooseContinueTarget(items, [assignment("a", null)])).toMatchObject({
      kind: "lesson",
      lessonSlug: "math-g1-u1-l01",
    });
    const lit: ProgressItem = {
      lessonId: "lit-1",
      lessonSlug: "lit-g1-u1-l01",
      lessonTitle: "Сказки",
      mastery: 0.9,
      attemptsCount: 1,
      lastActivityAt: "2026-12-05T10:00:00Z",
    };
    expect(chooseContinueTarget([...items, lit], [])).toMatchObject({
      kind: "lesson",
      lessonSlug: "lit-g1-u1-l01",
      title: "Сказки",
    });
    const fromAssignments = chooseContinueTarget(
      [],
      [assignment("later", "2026-12-20T00:00:00Z"), assignment("soon", "2026-12-05T00:00:00Z")],
    );
    expect(fromAssignments).toMatchObject({
      kind: "assignment",
      assignment: { id: "soon" },
    });
    expect(chooseContinueTarget([], [])).toBeNull();
    expect(chooseContinueTarget([], [assignment("done", null, "completed")])).toBeNull();
  });

  it("показывает три ближайших незавершённых задания", () => {
    const assignments = [
      assignment("done", null, "completed"),
      assignment("later", "2026-12-20T00:00:00Z"),
      assignment("none", null),
      assignment("soon", "2026-12-05T00:00:00Z"),
      assignment("mid", "2026-12-10T00:00:00Z"),
    ];
    expect(upcomingAssignments(assignments).map((item) => item.id)).toEqual([
      "soon",
      "mid",
      "later",
    ]);
  });
});
