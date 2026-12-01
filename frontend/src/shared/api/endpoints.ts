import { HttpApiClient, type ApiClientOptions } from "./client";
import type { Transport } from "./transport";
import type {
  AnswerPayload,
  Attempt,
  AttemptResult,
  AttemptStartPayload,
  CheckResult,
  LessonDetail,
} from "./lessonTypes";
import type {
  AuthSession,
  ClassSummary,
  CreateClassPayload,
  EmailLoginPayload,
  JoinClassPayload,
  RegisterPayload,
  StudentLoginPayload,
  UserProfile,
} from "./types";

export interface Api {
  /** Регистрация учителя или родителя (email + пароль). */
  register(payload: RegisterPayload): Promise<AuthSession>;
  /** Вход учителя/родителя/админа по email. */
  login(payload: EmailLoginPayload): Promise<AuthSession>;
  /** Вход ученика по коду класса + логину (без email). */
  loginStudent(payload: StudentLoginPayload): Promise<AuthSession>;
  /** Восстановление сессии по HttpOnly refresh-cookie. */
  refresh(): Promise<AuthSession>;
  logout(): Promise<void>;
  me(): Promise<UserProfile>;
  listClasses(): Promise<ClassSummary[]>;
  createClass(payload: CreateClassPayload): Promise<ClassSummary>;
  joinClass(payload: JoinClassPayload): Promise<ClassSummary>;
  /** Урок без правильных ответов (SPEC § 2). */
  getLesson(lessonId: string): Promise<LessonDetail>;
  /** Мгновенная проверка ответа серверным engine (SPEC § 3). */
  checkAnswer(lessonId: string, payload: AnswerPayload): Promise<CheckResult>;
  /** Начать попытку прохождения урока. */
  startAttempt(payload: AttemptStartPayload): Promise<Attempt>;
  /** Завершить попытку и получить разбор (solutionSteps только здесь). */
  finishAttempt(attemptId: string): Promise<AttemptResult>;
  getAccessToken(): string | null;
  setAccessToken(token: string | null): void;
}

export interface CreateApiOptions extends ApiClientOptions {
  transport: Transport;
}

/**
 * Typed-фасад над контрактами SPEC § 2. Один и тот же facade используется
 * и реальным API, и моками — переключение только на уровне транспорта.
 */
export function createApi(options: CreateApiOptions): Api {
  const client = new HttpApiClient(options);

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
    me: () => client.request<UserProfile>("/me"),
    listClasses: () => client.request<ClassSummary[]>("/classes"),
    createClass: (payload) =>
      client.request<ClassSummary>("/classes", { method: "POST", body: payload }),
    joinClass: (payload) =>
      client.request<ClassSummary>("/classes/join", { method: "POST", body: payload }),
    getLesson: (lessonId) =>
      client.request<LessonDetail>(`/lessons/${encodeURIComponent(lessonId)}`),
    checkAnswer: (lessonId, payload) =>
      client.request<CheckResult>(`/lessons/${encodeURIComponent(lessonId)}/check`, {
        method: "POST",
        body: payload,
      }),
    startAttempt: (payload) =>
      client.request<Attempt>("/attempts", { method: "POST", body: payload }),
    finishAttempt: (attemptId) =>
      client.request<AttemptResult>(`/attempts/${encodeURIComponent(attemptId)}/finish`, {
        method: "POST",
      }),
    getAccessToken: () => client.getAccessToken(),
    setAccessToken: (token) => client.setAccessToken(token),
  };
}
