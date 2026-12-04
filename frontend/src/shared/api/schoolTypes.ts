/** DTO учебного контура: классы, каталог, назначения, загрузки, прогресс. */

/** Нормализованный класс для UI (реальный API отдаёт `ownerTeacherId`). */
export interface ClassSummary {
  id: string;
  name: string;
  grade: number;
  schoolYear: string;
  teacherId: string;
  /** Код виден только владельцу класса. */
  inviteCode: string | null;
  memberCount: number;
  createdAt: string;
}

export interface CreateClassPayload {
  name: string;
  grade: number;
  schoolYear?: string;
}

export interface JoinClassPayload {
  inviteCode: string;
}

export type CourseLevel = "base" | "advanced";

export interface CourseSummary {
  id: string;
  subject: string;
  grade: number;
  level: CourseLevel;
  version: string;
  title: string;
  unitsCount: number;
  lessonsCount: number;
}

export interface CourseLesson {
  id: string;
  slug: string;
  title: string;
}

export interface CourseUnit {
  id: string;
  slug: string;
  order: number;
  title: string;
  lessons: CourseLesson[];
}

export interface CourseDetail {
  id: string;
  subject: string;
  grade: number;
  level: CourseLevel;
  version: string;
  title: string;
  units: CourseUnit[];
}

export type AssignmentKind = "classwork" | "homework";
export type AssignmentStatus = "pending" | "completed" | "overdue" | "active";

export interface Assignment {
  id: string;
  classId: string;
  lessonId: string;
  lessonSlug: string;
  lessonTitle: string;
  kind: AssignmentKind;
  dueAt: string | null;
  createdAt: string;
  completedCount: number;
  memberCount: number;
  status: AssignmentStatus;
}

export interface CreateAssignmentPayload {
  classId: string;
  lessonId: string;
  kind: AssignmentKind;
  dueAt?: string | null;
}

export interface ClassDashboardStudent {
  studentId: string;
  displayName: string;
  joinedAt: string;
  consentStatus: string;
  attemptsCount: number;
  masteryAvg: number;
  lastActivityAt: string | null;
}

export interface ClassDashboard {
  classId: string;
  className: string;
  memberCount: number;
  consentsGranted: number;
  consentsPending: number;
  assignmentsCount: number;
  averageMastery: number;
  activeStudents: number;
  students: ClassDashboardStudent[];
}

export type SubmissionStatus = "uploaded" | "reviewed" | "rejected";
export type ReviewVerdict = "accepted" | "rejected";

export interface Submission {
  id: string;
  studentId: string;
  studentName: string;
  attemptId: string | null;
  exerciseId: string | null;
  originalName: string;
  mime: string;
  sizeBytes: number;
  status: SubmissionStatus;
  verdict: ReviewVerdict | null;
  teacherComment: string | null;
  createdAt: string;
  reviewedAt: string | null;
  reviewedBy: string | null;
  signedUrl: string;
  expiresIn: number;
}

export interface SubmissionList {
  items: Submission[];
  total: number;
  limit: number;
  offset: number;
}

export interface UploadSubmissionPayload {
  file: File;
  attemptId?: string;
  exerciseId?: string;
}

export interface ReviewSubmissionPayload {
  verdict: ReviewVerdict;
  comment?: string | null;
}

export interface ProgressItem {
  lessonId: string;
  lessonSlug: string;
  lessonTitle: string;
  mastery: number;
  attemptsCount: number;
  lastActivityAt: string;
}

export interface Progress {
  studentId: string;
  items: ProgressItem[];
  total: number;
  averageMastery: number;
}
