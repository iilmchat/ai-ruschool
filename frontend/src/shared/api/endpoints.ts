import { HttpApiClient, type ApiClientOptions } from "./client";
import { toClassSummary, toLessonDetail, type ClassOutRaw } from "./adapters";
import type {
  ReviewAssistPayload,
  ReviewAssistResult,
} from "./aiTypes";
import type {
  AdminAuditList,
  AdminClassList,
  AdminUser,
  AdminUserList,
  LlmProvider,
  LlmProviderList,
  ProviderPayload,
  QuotaList,
  UpdateAdminUserPayload,
  UpdateQuotaPayload,
} from "./adminTypes";
import type {
  AnswerItem,
  AnswerPayload,
  AnswersBatchResponse,
  Attempt,
  AttemptResult,
  AttemptStartPayload,
  CheckResult,
  LessonDetail,
  LessonResponse,
} from "./lessonTypes";
import type {
  Assignment,
  ClassDashboard,
  ClassSummary,
  CourseDetail,
  CourseLevel,
  CourseSummary,
  CreateAssignmentPayload,
  CreateClassPayload,
  JoinClassPayload,
  Progress,
  ReviewSubmissionPayload,
  Submission,
  SubmissionList,
  SubmissionStatus,
  UploadSubmissionPayload,
} from "./schoolTypes";
import type {
  AuthSession,
  AuthTokens,
  EmailLoginPayload,
  RegisterPayload,
  StudentLoginPayload,
  UserProfile,
} from "./types";

export interface Api {
  register(payload: RegisterPayload): Promise<AuthSession>;
  login(payload: EmailLoginPayload): Promise<AuthSession>;
  loginStudent(payload: StudentLoginPayload): Promise<AuthSession>;
  refresh(): Promise<AuthTokens>;
  logout(): Promise<void>;
  me(): Promise<UserProfile>;

  listClasses(): Promise<ClassSummary[]>;
  createClass(payload: CreateClassPayload): Promise<ClassSummary>;
  joinClass(payload: JoinClassPayload): Promise<ClassSummary>;
  getClassDashboard(classId: string): Promise<ClassDashboard>;

  listCourses(level?: CourseLevel): Promise<CourseSummary[]>;
  getCourse(courseId: string): Promise<CourseDetail>;

  getLesson(lessonId: string): Promise<LessonDetail>;
  /** Мгновенная проверка без попытки (в `/check` нет attemptId — SPEC § 3). */
  checkAnswer(lessonId: string, payload: AnswerPayload): Promise<CheckResult>;

  startAttempt(payload: AttemptStartPayload): Promise<Attempt>;
  /** Батч ответов S-05: вердикты + сохранение в попытке. */
  submitAnswers(attemptId: string, answers: AnswerItem[]): Promise<CheckResult[]>;
  finishAttempt(attemptId: string): Promise<AttemptResult>;
  getAttempt(attemptId: string): Promise<AttemptResult>;

  listMyAssignments(): Promise<Assignment[]>;
  listClassAssignments(classId: string): Promise<Assignment[]>;
  createAssignment(payload: CreateAssignmentPayload): Promise<Assignment>;

  listSubmissions(status?: SubmissionStatus): Promise<SubmissionList>;
  getSubmission(submissionId: string): Promise<Submission>;
  uploadSubmission(payload: UploadSubmissionPayload): Promise<Submission>;
  reviewSubmission(
    submissionId: string,
    payload: ReviewSubmissionPayload,
  ): Promise<Submission>;

  getMyProgress(): Promise<Progress>;

  reviewAssist(payload: ReviewAssistPayload): Promise<ReviewAssistResult>;

  listAdminUsers(params?: {
    role?: string;
    q?: string;
    limit?: number;
    offset?: number;
  }): Promise<AdminUserList>;
  updateAdminUser(id: string, payload: UpdateAdminUserPayload): Promise<AdminUser>;
  listAdminClasses(): Promise<AdminClassList>;
  listAdminProviders(): Promise<LlmProviderList>;
  createAdminProvider(payload: ProviderPayload): Promise<LlmProvider>;
  updateAdminProvider(id: string, payload: Partial<ProviderPayload>): Promise<LlmProvider>;
  deleteAdminProvider(id: string): Promise<LlmProvider>;
  listAdminQuotas(): Promise<QuotaList>;
  updateAdminQuota(id: string, payload: UpdateQuotaPayload): Promise<QuotaList["items"][number]>;
  listAdminAudit(params?: {
    action?: string;
    actorId?: string;
    limit?: number;
    offset?: number;
  }): Promise<AdminAuditList>;

  getAccessToken(): string | null;
  setAccessToken(token: string | null): void;
}

export interface CreateApiOptions extends ApiClientOptions {
  transport: import("./transport").Transport;
}

function unwrapList<T>(data: { items: T[] }): T[] {
  return data.items;
}

function toAnswerItem(payload: AnswerPayload): AnswerItem {
  const item: AnswerItem = {
    exerciseId: payload.exerciseId,
    type: payload.type,
    hintsUsed: payload.hintsUsed,
  };
  switch (payload.type) {
    case "single_choice":
      item.selectedIndex = payload.selectedIndex;
      break;
    case "multi_choice":
      item.selectedIndexes = payload.selectedIndexes;
      break;
    case "numeric_input":
    case "text_input":
    case "expression":
      item.value = payload.value;
      break;
    case "fraction":
      item.numerator = payload.numerator;
      item.denominator = payload.denominator;
      break;
    case "ordering":
      item.order = payload.order;
      break;
    case "matching":
      item.pairs = payload.pairs;
      break;
    case "manual_review":
      break;
  }
  return item;
}

/**
 * Typed-фасад контрактов SPEC § 2. Один и тот же facade используется
 * и реальным API, и моками — переключение только на уровне транспорта.
 */
export function createApi(options: CreateApiOptions): Api {
  const client = new HttpApiClient(options);
  // Контент урока статичен: кэш убирает повторные GET при StrictMode/возврате.
  const lessonCache = new Map<string, Promise<LessonDetail>>();

  const authenticate = async (
    path: string,
    body: RegisterPayload | EmailLoginPayload | StudentLoginPayload,
  ): Promise<AuthSession> => {
    const session = await client.request<AuthSession>(path, {
      method: "POST",
      body,
      refresh: false,
    });
    client.setAccessToken(session.accessToken);
    return session;
  };

  return {
    register: (payload) => authenticate("/auth/register", payload),
    login: (payload) => authenticate("/auth/login", payload),
    loginStudent: (payload) => authenticate("/auth/login", payload),
    refresh: () => client.refreshSession(),
    logout: async () => {
      try {
        await client.request<null>("/auth/logout", { method: "POST", refresh: false });
      } finally {
        client.setAccessToken(null);
      }
    },
    me: () => client.request<UserProfile>("/auth/me"),

    listClasses: () =>
      client
        .request<{ items: ClassOutRaw[]; total: number }>("/classes")
        .then((data) => data.items.map(toClassSummary)),
    createClass: (payload) =>
      client
        .request<ClassOutRaw>("/classes", { method: "POST", body: payload })
        .then(toClassSummary),
    joinClass: (payload) =>
      client
        .request<ClassOutRaw>("/classes/join", { method: "POST", body: payload })
        .then(toClassSummary),
    getClassDashboard: (classId) =>
      client.request<ClassDashboard>(`/classes/${encodeURIComponent(classId)}/dashboard`),

    listCourses: (level) =>
      client
        .request<{ items: CourseSummary[]; total: number }>("/courses", {
          query: { level },
        })
        .then(unwrapList),
    getCourse: (courseId) =>
      client.request<CourseDetail>(`/courses/${encodeURIComponent(courseId)}`),

    getLesson: (lessonId) => {
      const cached = lessonCache.get(lessonId);
      if (cached) {
        return cached;
      }
      const request = client
        .request<LessonResponse>(`/lessons/${encodeURIComponent(lessonId)}`)
        .then(toLessonDetail);
      lessonCache.set(lessonId, request);
      request.catch(() => lessonCache.delete(lessonId));
      return request;
    },
    checkAnswer: (lessonId, payload) => {
      const body: Record<string, unknown> = { ...payload };
      delete body.attemptId;
      delete body.file;
      delete body.fileName;
      return client.request<CheckResult>(
        `/lessons/${encodeURIComponent(lessonId)}/check`,
        { method: "POST", body },
      );
    },

    startAttempt: (payload) =>
      client.request<Attempt>("/attempts", { method: "POST", body: payload }),
    submitAnswers: (attemptId, answers) =>
      client
        .request<AnswersBatchResponse>(
          `/attempts/${encodeURIComponent(attemptId)}/answers`,
          { method: "POST", body: { answers } },
        )
        .then((data) => data.items),
    finishAttempt: (attemptId) =>
      client.request<AttemptResult>(
        `/attempts/${encodeURIComponent(attemptId)}/finish`,
        { method: "POST" },
      ),
    getAttempt: (attemptId) =>
      client.request<AttemptResult>(`/attempts/${encodeURIComponent(attemptId)}`),

    listMyAssignments: () =>
      client
        .request<{ items: Assignment[]; total: number }>("/assignments/my")
        .then(unwrapList),
    listClassAssignments: (classId) =>
      client
        .request<{ items: Assignment[]; total: number }>(
          `/classes/${encodeURIComponent(classId)}/assignments`,
        )
        .then(unwrapList),
    createAssignment: (payload) =>
      client.request<Assignment>("/assignments", { method: "POST", body: payload }),

    listSubmissions: (status = "uploaded") =>
      client.request<SubmissionList>("/submissions", { query: { status } }),
    getSubmission: (submissionId) =>
      client.request<Submission>(`/submissions/${encodeURIComponent(submissionId)}`),
    uploadSubmission: (payload) => {
      const form = new FormData();
      form.append("file", payload.file, payload.file.name);
      if (payload.attemptId) {
        form.append("attemptId", payload.attemptId);
      }
      if (payload.exerciseId) {
        form.append("exerciseId", payload.exerciseId);
      }
      return client.request<Submission>("/submissions", { method: "POST", form });
    },
    reviewSubmission: (submissionId, payload) =>
      client.request<Submission>(
        `/submissions/${encodeURIComponent(submissionId)}/review`,
        { method: "POST", body: payload },
      ),

    getMyProgress: () => client.request<Progress>("/progress/my"),

    reviewAssist: (payload) =>
      client.request<ReviewAssistResult>("/ai/review-assist", {
        method: "POST",
        body: payload,
      }),

    listAdminUsers: (params = {}) =>
      client.request<AdminUserList>("/admin/users", {
        query: {
          role: params.role || undefined,
          q: params.q || undefined,
          limit: params.limit,
          offset: params.offset,
        },
      }),
    updateAdminUser: (id, payload) =>
      client.request<AdminUser>(`/admin/users/${encodeURIComponent(id)}`, {
        method: "PATCH",
        body: payload,
      }),
    listAdminClasses: () => client.request<AdminClassList>("/admin/classes"),
    listAdminProviders: () => client.request<LlmProviderList>("/admin/providers"),
    createAdminProvider: (payload) =>
      client.request<LlmProvider>("/admin/providers", { method: "POST", body: payload }),
    updateAdminProvider: (id, payload) =>
      client.request<LlmProvider>(`/admin/providers/${encodeURIComponent(id)}`, {
        method: "PUT",
        body: payload,
      }),
    deleteAdminProvider: (id) =>
      client.request<LlmProvider>(`/admin/providers/${encodeURIComponent(id)}`, {
        method: "DELETE",
      }),
    listAdminQuotas: () => client.request<QuotaList>("/admin/quotas"),
    updateAdminQuota: (id, payload) =>
      client.request<QuotaList["items"][number]>(
        `/admin/quotas/${encodeURIComponent(id)}`,
        { method: "PUT", body: payload },
      ),
    listAdminAudit: (params = {}) =>
      client.request<AdminAuditList>("/admin/audit", {
        query: {
          action: params.action || undefined,
          actorId: params.actorId || undefined,
          limit: params.limit,
          offset: params.offset,
        },
      }),

    getAccessToken: () => client.getAccessToken(),
    setAccessToken: (token) => client.setAccessToken(token),
  };
}

export { toAnswerItem };
