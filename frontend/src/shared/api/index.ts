import { emitUnauthorized } from "./authEvents";
import { createApi, type Api } from "./endpoints";
import { createMockTransport } from "./mock/transport";
import { fetchTransport, type Transport } from "./transport";

export type ApiMode = "mock" | "real";

/**
 * Один переключатель режима API (S-07):
 * `VITE_API_MODE=mock` — типизированные моки по SPEC;
 * `VITE_API_MODE=real` — реальный backend через fetch + refresh-cookie.
 */
export const API_MODE: ApiMode =
  import.meta.env.MODE === "test" || import.meta.env.VITE_API_MODE !== "real"
    ? "mock"
    : "real";
export const IS_MOCK_MODE = API_MODE === "mock";

const baseUrl = import.meta.env.VITE_API_BASE ?? "/api/v1";

const transport: Transport = IS_MOCK_MODE
  ? createMockTransport({ baseUrl })
  : fetchTransport;

/** Единственный экземпляр API-фасада для приложения. */
export const api: Api = createApi({
  baseUrl,
  transport,
  onUnauthorized: emitUnauthorized,
});

export { ApiError, NETWORK_ERROR_CODE, isApiError } from "./errors";
export { subscribeUnauthorized } from "./authEvents";
export { toAnswerItem, type Api } from "./endpoints";
export type {
  AnswerItem,
  AnswerPayload,
  AnswersBatchResponse,
  Attempt,
  AttemptAnswer,
  AttemptResult,
  AttemptStartPayload,
  AttemptStatus,
  CheckResult,
  Difficulty,
  ExerciseType,
  FigureArc,
  FigureDatum,
  FigureKind,
  FigurePoint,
  FigureSpec,
  LessonBlock,
  LessonBlockType,
  LessonContent,
  LessonDetail,
  LessonExercise,
  LessonResponse,
  MatchPairOption,
  VerdictKind,
} from "./lessonTypes";
export type {
  AdminAuditAction,
  AdminAuditEntry,
  AdminAuditList,
  AdminClass,
  AdminClassList,
  AdminUser,
  AdminUserList,
  LlmProvider,
  LlmProviderList,
  ProviderKind,
  ProviderPayload,
  ProviderQuota,
  QuotaList,
  UpdateAdminUserPayload,
  UpdateQuotaPayload,
} from "./adminTypes";
export type {
  ReviewAssistFlag,
  ReviewAssistFlagCode,
  ReviewAssistPayload,
  ReviewAssistResult,
} from "./aiTypes";
export type {
  Assignment,
  AssignmentKind,
  AssignmentStatus,
  ClassDashboard,
  ClassDashboardStudent,
  ClassSummary,
  CourseDetail,
  CourseLesson,
  CourseLevel,
  CourseSummary,
  CourseUnit,
  CreateAssignmentPayload,
  CreateClassPayload,
  JoinClassPayload,
  Progress,
  ProgressItem,
  ReviewSubmissionPayload,
  ReviewVerdict,
  Submission,
  SubmissionList,
  SubmissionStatus,
  UploadSubmissionPayload,
} from "./schoolTypes";
export type {
  AgeGroup,
  AuthSession,
  AuthTokens,
  EmailLoginPayload,
  Paginated,
  RegisterPayload,
  Role,
  StudentLoginPayload,
  UserProfile,
} from "./types";
