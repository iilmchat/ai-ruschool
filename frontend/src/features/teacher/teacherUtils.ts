import type {
  Assignment,
  AssignmentKind,
  ClassDashboardStudent,
  SubmissionStatus,
} from "../../shared/api";

export type StudentSortKey = "name" | "mastery" | "attempts" | "activity";
export type SortDirection = "asc" | "desc";
export type AssignmentFilter = "all" | AssignmentKind;
export type AssignmentStatus = "active" | "overdue" | "completed";
export type QueueFilter = Extract<SubmissionStatus, "uploaded" | "reviewed">;

const ATTENTION_DAYS = 7;
const ATTENTION_MASTERY = 0.5;

/** «Требует внимания»: mastery < 50 % или нет активности > 7 дней. */
export function needsAttention(
  student: ClassDashboardStudent,
  now: number = Date.now(),
): boolean {
  if (student.masteryAvg < ATTENTION_MASTERY) {
    return true;
  }
  if (!student.lastActivityAt) {
    return true;
  }
  const last = new Date(student.lastActivityAt).getTime();
  if (Number.isNaN(last)) {
    return true;
  }
  return now - last > ATTENTION_DAYS * 24 * 3600 * 1000;
}

export function filterStudents(
  students: ClassDashboardStudent[],
  query: string,
): ClassDashboardStudent[] {
  const normalized = query.trim().toLocaleLowerCase("ru");
  if (!normalized) {
    return students;
  }
  return students.filter((student) =>
    student.displayName.toLocaleLowerCase("ru").includes(normalized),
  );
}

function activityValue(student: ClassDashboardStudent): number {
  if (!student.lastActivityAt) {
    return 0;
  }
  const value = new Date(student.lastActivityAt).getTime();
  return Number.isNaN(value) ? 0 : value;
}

/** Стабильная сортировка учеников; null-активность считается самой старой. */
export function sortStudents(
  students: ClassDashboardStudent[],
  key: StudentSortKey,
  direction: SortDirection,
): ClassDashboardStudent[] {
  const factor = direction === "asc" ? 1 : -1;
  return [...students].sort((first, second) => {
    let result = 0;
    switch (key) {
      case "name":
        result = first.displayName.localeCompare(second.displayName, "ru");
        break;
      case "mastery":
        result = first.masteryAvg - second.masteryAvg;
        break;
      case "attempts":
        result = first.attemptsCount - second.attemptsCount;
        break;
      case "activity":
        result = activityValue(first) - activityValue(second);
        break;
    }
    if (result === 0) {
      result = first.displayName.localeCompare(second.displayName, "ru");
    }
    return result * factor;
  });
}

/** Статус назначения вычисляется на клиенте (API отдаёт только active). */
export function assignmentStatus(
  assignment: Assignment,
  now: number = Date.now(),
): AssignmentStatus {
  if (
    assignment.memberCount > 0 &&
    assignment.completedCount >= assignment.memberCount
  ) {
    return "completed";
  }
  if (assignment.dueAt) {
    const due = new Date(assignment.dueAt).getTime();
    if (!Number.isNaN(due) && due < now) {
      return "overdue";
    }
  }
  return "active";
}

export function filterAssignments(
  assignments: Assignment[],
  filter: AssignmentFilter,
): Assignment[] {
  return filter === "all"
    ? assignments
    : assignments.filter((assignment) => assignment.kind === filter);
}

/** Сортировка по сроку: без срока — в конце при любом направлении. */
export function sortAssignments(
  assignments: Assignment[],
  direction: SortDirection,
): Assignment[] {
  const factor = direction === "asc" ? 1 : -1;
  return [...assignments].sort((first, second) => {
    if (!first.dueAt && !second.dueAt) {
      return first.createdAt.localeCompare(second.createdAt);
    }
    if (!first.dueAt) {
      return 1;
    }
    if (!second.dueAt) {
      return -1;
    }
    return first.dueAt.localeCompare(second.dueAt) * factor;
  });
}

export function filterByQueueStatus<T extends { status: SubmissionStatus }>(
  submissions: T[],
  filter: QueueFilter,
): T[] {
  return submissions.filter((submission) => submission.status === filter);
}
