import { emitUnauthorized } from "./authEvents";
import { createApi, type Api } from "./endpoints";
import { createMockTransport } from "./mock/transport";
import { fetchTransport, type Transport } from "./transport";

export type ApiMode = "mock" | "real";

/**
 * Один переключатель режима API (S-07 DoD):
 * `VITE_API_MODE=mock` — типизированные моки по SPEC § 2 (по умолчанию);
 * `VITE_API_MODE=real` — реальный backend через fetch + refresh-cookie.
 */
export const API_MODE: ApiMode = import.meta.env.VITE_API_MODE === "real" ? "real" : "mock";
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
export type { Api } from "./endpoints";
export type {
  AnswerPayload,
  Attempt,
  AttemptExerciseResult,
  AttemptResult,
  AttemptStartPayload,
  AttemptStatus,
  CheckResult,
  Difficulty,
  ExerciseType,
  LessonBlock,
  LessonBlockType,
  LessonDetail,
  LessonExercise,
  MatchPairOption,
  VerdictKind,
} from "./lessonTypes";
export type {
  AgeGroup,
  AuthSession,
  ClassSummary,
  CreateClassPayload,
  EmailLoginPayload,
  JoinClassPayload,
  Paginated,
  RegisterPayload,
  Role,
  StudentLoginPayload,
  UserProfile,
} from "./types";
