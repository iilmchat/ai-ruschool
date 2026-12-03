import type { Assignment, ProgressItem } from "../../shared/api";

export type ProgressFilter = "all" | "math" | "russian" | "literature";
export type ProgressStatus = "in_progress" | "mastered";

/** Единый порог «освоено» (mastery 0..1). */
export const MASTERY_MASTERED_THRESHOLD = 0.8;

const SUBJECT_PREFIXES: Record<Exclude<ProgressFilter, "all">, string> = {
  math: "math-",
  russian: "rus-",
  literature: "lit-",
};

export function progressStatus(mastery: number): ProgressStatus {
  return mastery >= MASTERY_MASTERED_THRESHOLD ? "mastered" : "in_progress";
}

export function isMastered(mastery: number): boolean {
  return progressStatus(mastery) === "mastered";
}

/** math-*, rus-*, lit-* — префиксы slug из контента. */
export function filterProgress(
  items: ProgressItem[],
  filter: ProgressFilter,
): ProgressItem[] {
  if (filter === "all") {
    return items;
  }
  const prefix = SUBJECT_PREFIXES[filter];
  return items.filter((item) => item.lessonSlug.startsWith(prefix));
}

export function sortByRecentActivity(items: ProgressItem[]): ProgressItem[] {
  return [...items].sort(
    (first, second) =>
      new Date(second.lastActivityAt).getTime() - new Date(first.lastActivityAt).getTime(),
  );
}

export interface ProgressSummary {
  averageMastery: number;
  inProgress: number;
  mastered: number;
  lastActivityAt: string | null;
}

export function summarizeProgress(items: ProgressItem[]): ProgressSummary {
  if (items.length === 0) {
    return { averageMastery: 0, inProgress: 0, mastered: 0, lastActivityAt: null };
  }
  const average =
    items.reduce((sum, item) => sum + item.mastery, 0) / items.length;
  const last = items.reduce<string | null>((current, item) => {
    if (!current) {
      return item.lastActivityAt;
    }
    return new Date(item.lastActivityAt).getTime() > new Date(current).getTime()
      ? item.lastActivityAt
      : current;
  }, null);
  return {
    averageMastery: average,
    inProgress: items.filter((item) => !isMastered(item.mastery)).length,
    mastered: items.filter((item) => isMastered(item.mastery)).length,
    lastActivityAt: last,
  };
}

export type ContinueTarget =
  | { kind: "lesson"; lessonSlug: string; title: string }
  | { kind: "assignment"; assignment: Assignment };

/** Последний по активности урок, иначе ближайшее незавершённое назначение. */
export function chooseContinueTarget(
  items: ProgressItem[],
  assignments: Assignment[],
): ContinueTarget | null {
  const recent = sortByRecentActivity(items)[0];
  if (recent) {
    return { kind: "lesson", lessonSlug: recent.lessonSlug, title: recent.lessonTitle };
  }
  const upcoming = assignments
    .filter((assignment) => assignment.status !== "completed")
    .sort((first, second) => {
      if (!first.dueAt && !second.dueAt) {
        return first.createdAt.localeCompare(second.createdAt);
      }
      if (!first.dueAt) {
        return 1;
      }
      if (!second.dueAt) {
        return -1;
      }
      return first.dueAt.localeCompare(second.dueAt);
    });
  return upcoming.length > 0 ? { kind: "assignment", assignment: upcoming[0] } : null;
}

/** Три ближайших незавершённых задания по сроку. */
export function upcomingAssignments(assignments: Assignment[], limit = 3): Assignment[] {
  return assignments
    .filter((assignment) => assignment.status !== "completed")
    .sort((first, second) => {
      if (!first.dueAt && !second.dueAt) {
        return first.createdAt.localeCompare(second.createdAt);
      }
      if (!first.dueAt) {
        return 1;
      }
      if (!second.dueAt) {
        return -1;
      }
      return first.dueAt.localeCompare(second.dueAt);
    })
    .slice(0, limit);
}
