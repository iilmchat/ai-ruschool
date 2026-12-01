import type { HttpMethod } from "../transport";
import type { ApiEnvelope, AuthSession } from "../types";
import type {
  Attempt,
  AttemptExerciseResult,
  AttemptResult,
  VerdictKind,
} from "../lessonTypes";
import {
  createSeedDb,
  toClassSummary,
  toProfile,
  type MockClassRecord,
  type MockDb,
  type MockUserRecord,
} from "./db";
import { evaluateAnswer } from "./lessonEngine";
import {
  MOCK_LESSON_ID,
  buildMockLesson,
  findMockExercise,
  mockSolutionSteps,
} from "./lessonFixture";

/** Ключ sessionStorage: имитация HttpOnly refresh-cookie в мок-режиме. */
export const MOCK_REFRESH_STORAGE_KEY = "ruschool.mock.refresh";

interface PersistedRefresh {
  token: string;
  userId: string;
}

interface MockAttemptExercise {
  verdict: VerdictKind;
  score: number;
  maxScore: number;
  hintsUsed: number;
}

/** Попытка в памяти мок-сервера: последние вердикты по заданиям урока. */
export interface MockAttemptRecord {
  id: string;
  lessonId: string;
  studentId: string;
  status: "in_progress" | "finished";
  startedAt: string;
  finishedAt: string | null;
  results: Map<string, MockAttemptExercise>;
}

export interface MockStore {
  db: MockDb;
  accessTokens: Map<string, string>;
  refreshTokens: Map<string, string>;
  attempts: MockAttemptRecord[];
  readRefreshToken(): string | null;
  saveRefresh(value: PersistedRefresh): void;
  clearRefresh(): void;
}

export interface MockRequest {
  method: HttpMethod;
  /** Путь без базы API, например `/auth/login`. */
  path: string;
  body: unknown;
  accessToken: string | null;
}

export interface MockResult {
  status: number;
  envelope: ApiEnvelope<unknown>;
}

function readPersistedRefresh(): PersistedRefresh | null {
  if (typeof sessionStorage === "undefined") {
    return null;
  }
  try {
    const raw = sessionStorage.getItem(MOCK_REFRESH_STORAGE_KEY);
    if (!raw) {
      return null;
    }
    const parsed = JSON.parse(raw) as Partial<PersistedRefresh>;
    return typeof parsed.token === "string" && typeof parsed.userId === "string"
      ? { token: parsed.token, userId: parsed.userId }
      : null;
  } catch {
    return null;
  }
}

/** Создаёт изолированное состояние мока (новая вкладка/тест — свой мир). */
export function createMockStore(): MockStore {
  const db = createSeedDb();
  const accessTokens = new Map<string, string>();
  const refreshTokens = new Map<string, string>();

  const persisted = readPersistedRefresh();
  if (persisted) {
    refreshTokens.set(persisted.token, persisted.userId);
  }

  return {
    db,
    accessTokens,
    refreshTokens,
    attempts: [],
    readRefreshToken: () => {
      const saved = readPersistedRefresh();
      return saved && refreshTokens.has(saved.token) ? saved.token : null;
    },
    saveRefresh: (value) => {
      if (typeof sessionStorage === "undefined") {
        return;
      }
      sessionStorage.setItem(MOCK_REFRESH_STORAGE_KEY, JSON.stringify(value));
    },
    clearRefresh: () => {
      if (typeof sessionStorage !== "undefined") {
        sessionStorage.removeItem(MOCK_REFRESH_STORAGE_KEY);
      }
    },
  };
}

function ok<T>(data: T, status = 200): MockResult {
  return { status, envelope: { success: true, data, message: null } };
}

function fail(status: number, code: string, message: string): MockResult {
  return { status, envelope: { success: false, data: { code }, message } };
}

function asRecord(value: unknown): Record<string, unknown> {
  return typeof value === "object" && value !== null ? (value as Record<string, unknown>) : {};
}

function str(record: Record<string, unknown>, key: string): string {
  const value = record[key];
  return typeof value === "string" ? value : "";
}

let sequence = 0;

function makeToken(kind: "access" | "refresh"): string {
  sequence += 1;
  return `mock-${kind}-${Date.now().toString(36)}-${sequence}-${Math.random()
    .toString(36)
    .slice(2, 8)}`;
}

function makeInviteCode(db: MockDb): string {
  const alphabet = "ABCDEFGHJKLMNPQRSTUVWXYZ23456789";
  let code = "";
  do {
    code = Array.from(
      { length: 6 },
      () => alphabet[Math.floor(Math.random() * alphabet.length)],
    ).join("");
  } while (db.classes.some((cls) => cls.inviteCode === `CLS-${code}`));
  return `CLS-${code}`;
}

function resolveUser(store: MockStore, accessToken: string | null): MockUserRecord | null {
  if (!accessToken) {
    return null;
  }
  const userId = store.accessTokens.get(accessToken);
  return userId ? (store.db.users.find((user) => user.id === userId) ?? null) : null;
}

function issueSession(store: MockStore, user: MockUserRecord): MockResult {
  const accessToken = makeToken("access");
  const refreshToken = makeToken("refresh");
  store.accessTokens.set(accessToken, user.id);
  store.refreshTokens.set(refreshToken, user.id);
  store.saveRefresh({ token: refreshToken, userId: user.id });
  const session: AuthSession = {
    accessToken,
    tokenType: "bearer",
    user: toProfile(user),
  };
  return ok(session);
}

function unauthorized(message = "Нужно войти снова"): MockResult {
  return fail(401, "unauthorized", message);
}

function invalidEmailLogin(): MockResult {
  return fail(401, "invalid_credentials", "Неверный email или пароль");
}

function invalidStudentLogin(): MockResult {
  return fail(401, "invalid_credentials", "Проверьте код класса, логин и пароль");
}

const EMAIL_PATTERN = /^[^\s@]+@[^\s@]+\.[^\s@]+$/;

function safeDecode(value: string): string {
  try {
    return decodeURIComponent(value);
  } catch {
    return value;
  }
}

function toPublicAttempt(attempt: MockAttemptRecord): Attempt {
  return {
    id: attempt.id,
    lessonId: attempt.lessonId,
    status: attempt.status,
    startedAt: attempt.startedAt,
    finishedAt: attempt.finishedAt,
  };
}

function roundScore(value: number): number {
  return Math.round((value + Number.EPSILON) * 10_000) / 10_000;
}

function toAttemptResult(attempt: MockAttemptRecord): AttemptResult {
  const lesson = buildMockLesson();
  let score = 0;
  let maxScore = 0;
  const exercises: AttemptExerciseResult[] = lesson.exercises.map((exercise) => {
    const saved = attempt.results.get(exercise.id);
    const exerciseScore = saved?.score ?? 0;
    const exerciseMax = saved?.maxScore ?? exercise.points;
    score += exerciseScore;
    maxScore += exerciseMax;
    return {
      exerciseId: exercise.id,
      verdict: saved?.verdict ?? null,
      score: exerciseScore,
      maxScore: exerciseMax,
      hintsUsed: saved?.hintsUsed ?? 0,
      // Разбор раскрывается только после finish (SPEC § 3, CONTENT_MODEL § 4).
      solutionSteps: mockSolutionSteps(exercise.id),
    };
  });
  return {
    ...toPublicAttempt(attempt),
    score: roundScore(score),
    maxScore: roundScore(maxScore),
    exercises,
  };
}

/**
 * Роутер мок-API по контрактам SPEC § 2. Возвращает тот же конверт
 * `{success, data, message}`, что и реальный backend.
 */
export function handleMockRequest(store: MockStore, request: MockRequest): MockResult {
  const path = request.path.replace(/\/+$/, "") || "/";
  const { method } = request;

  if (method === "POST" && path === "/auth/register") {
    const body = asRecord(request.body);
    const role = str(body, "role");
    const email = str(body, "email").trim().toLowerCase();
    const password = str(body, "password");
    const displayName = str(body, "displayName").trim();

    if (role !== "teacher" && role !== "parent") {
      return fail(422, "validation_error", "Укажите роль: учитель или родитель");
    }
    if (!EMAIL_PATTERN.test(email)) {
      return fail(422, "validation_error", "Проверьте email");
    }
    if (password.length < 6) {
      return fail(422, "validation_error", "Пароль должен быть не короче 6 символов");
    }
    if (displayName.length < 2 || displayName.length > 60) {
      return fail(422, "validation_error", "Имя должно быть от 2 до 60 символов");
    }
    if (store.db.users.some((user) => user.email?.toLowerCase() === email)) {
      return fail(409, "email_taken", "Этот email уже занят");
    }

    const user: MockUserRecord = {
      id: `u-${makeToken("access")}`,
      role,
      displayName,
      email,
      password,
      ageGroup: "adult",
    };
    store.db.users.push(user);
    return issueSession(store, user);
  }

  if (method === "POST" && path === "/auth/login") {
    const body = asRecord(request.body);

    if (str(body, "inviteCode").length > 0) {
      const inviteCode = str(body, "inviteCode").trim().toUpperCase();
      const login = str(body, "login").trim().toLowerCase();
      const password = str(body, "password");
      const cls = store.db.classes.find((item) => item.inviteCode.toUpperCase() === inviteCode);
      if (!cls) {
        return invalidStudentLogin();
      }
      const memberIds = new Set(
        store.db.memberships
          .filter((membership) => membership.classId === cls.id)
          .map((membership) => membership.studentId),
      );
      const user = store.db.users.find(
        (item) =>
          item.role === "student" &&
          item.login?.toLowerCase() === login &&
          item.password === password &&
          memberIds.has(item.id),
      );
      return user ? issueSession(store, user) : invalidStudentLogin();
    }

    const email = str(body, "email").trim().toLowerCase();
    const password = str(body, "password");
    const user = store.db.users.find(
      (item) => item.email?.toLowerCase() === email && item.password === password,
    );
    if (!user || user.role === "student") {
      return invalidEmailLogin();
    }
    return issueSession(store, user);
  }

  if (method === "POST" && path === "/auth/refresh") {
    const refreshToken = store.readRefreshToken();
    const userId = refreshToken ? store.refreshTokens.get(refreshToken) : undefined;
    const user = userId ? store.db.users.find((item) => item.id === userId) : undefined;
    if (!refreshToken || !userId || !user) {
      return fail(401, "refresh_invalid", "Сессия истекла. Войдите снова.");
    }
    store.refreshTokens.delete(refreshToken);
    return issueSession(store, user);
  }

  if (method === "POST" && path === "/auth/logout") {
    if (request.accessToken) {
      store.accessTokens.delete(request.accessToken);
    }
    const refreshToken = store.readRefreshToken();
    if (refreshToken) {
      store.refreshTokens.delete(refreshToken);
    }
    store.clearRefresh();
    return ok(null);
  }

  if (method === "GET" && path === "/me") {
    const user = resolveUser(store, request.accessToken);
    return user ? ok(toProfile(user)) : unauthorized();
  }

  if (method === "GET" && path === "/classes") {
    const user = resolveUser(store, request.accessToken);
    if (!user) {
      return unauthorized();
    }
    const classes = store.db.classes.filter((cls) => {
      if (user.role === "teacher") {
        return cls.teacherId === user.id;
      }
      if (user.role === "student") {
        return store.db.memberships.some(
          (membership) => membership.classId === cls.id && membership.studentId === user.id,
        );
      }
      if (user.role === "admin") {
        return true;
      }
      return false;
    });
    return ok(classes.map((cls) => toClassSummary(store.db, cls)));
  }

  if (method === "POST" && path === "/classes") {
    const user = resolveUser(store, request.accessToken);
    if (!user) {
      return unauthorized();
    }
    if (user.role !== "teacher") {
      return fail(403, "forbidden", "Создавать классы может только учитель");
    }
    const body = asRecord(request.body);
    const name = str(body, "name").trim();
    const grade = Number(body.grade);
    if (name.length < 2 || name.length > 60) {
      return fail(422, "validation_error", "Название класса — от 2 до 60 символов");
    }
    if (!Number.isInteger(grade) || grade < 1 || grade > 11) {
      return fail(422, "validation_error", "Класс — от 1 до 11");
    }
    const cls: MockClassRecord = {
      id: `c-${makeToken("access")}`,
      name,
      grade,
      inviteCode: makeInviteCode(store.db),
      teacherId: user.id,
      createdAt: new Date().toISOString(),
    };
    store.db.classes.push(cls);
    return ok(toClassSummary(store.db, cls));
  }

  if (method === "POST" && path === "/classes/join") {
    const user = resolveUser(store, request.accessToken);
    if (!user) {
      return unauthorized();
    }
    if (user.role !== "student") {
      return fail(403, "forbidden", "Присоединиться к классу может только ученик");
    }
    const body = asRecord(request.body);
    const inviteCode = str(body, "inviteCode").trim().toUpperCase();
    const cls = store.db.classes.find((item) => item.inviteCode.toUpperCase() === inviteCode);
    if (!cls) {
      return fail(404, "class_not_found", "Класс с таким кодом не найден");
    }
    const alreadyMember = store.db.memberships.some(
      (membership) => membership.classId === cls.id && membership.studentId === user.id,
    );
    if (!alreadyMember) {
      store.db.memberships.push({ classId: cls.id, studentId: user.id });
    }
    return ok(toClassSummary(store.db, cls));
  }

  const lessonMatch = /^\/lessons\/([^/]+)$/.exec(path);
  if (method === "GET" && lessonMatch) {
    const user = resolveUser(store, request.accessToken);
    if (!user) {
      return unauthorized();
    }
    const lessonId = safeDecode(lessonMatch[1]);
    if (lessonId !== MOCK_LESSON_ID) {
      return fail(404, "lesson_not_found", "Урок не найден");
    }
    return ok(buildMockLesson());
  }

  const checkMatch = /^\/lessons\/([^/]+)\/check$/.exec(path);
  if (method === "POST" && checkMatch) {
    const user = resolveUser(store, request.accessToken);
    if (!user) {
      return unauthorized();
    }
    const lessonId = safeDecode(checkMatch[1]);
    if (lessonId !== MOCK_LESSON_ID) {
      return fail(404, "lesson_not_found", "Урок не найден");
    }
    const body = asRecord(request.body);
    const exerciseId = str(body, "exerciseId");
    const exercise = findMockExercise(exerciseId);
    if (!exercise) {
      return fail(404, "exercise_not_found", "Задание не найдено");
    }
    const evaluation = evaluateAnswer(exercise, body);
    if ("error" in evaluation) {
      return fail(422, "validation_error", evaluation.error);
    }

    const attemptId = str(body, "attemptId");
    const attempt = attemptId
      ? store.attempts.find((item) => item.id === attemptId && item.studentId === user.id)
      : undefined;
    if (attempt && attempt.status === "in_progress") {
      attempt.results.set(exerciseId, {
        verdict: evaluation.result.verdict,
        score: evaluation.result.score,
        maxScore: evaluation.result.maxScore,
        hintsUsed: Number(body.hintsUsed ?? 0),
      });
    }
    return ok(evaluation.result);
  }

  if (method === "POST" && path === "/attempts") {
    const user = resolveUser(store, request.accessToken);
    if (!user) {
      return unauthorized();
    }
    const body = asRecord(request.body);
    const lessonId = str(body, "lessonId");
    if (lessonId !== MOCK_LESSON_ID) {
      return fail(404, "lesson_not_found", "Урок не найден");
    }
    const attempt: MockAttemptRecord = {
      id: `attempt-${makeToken("access")}`,
      lessonId,
      studentId: user.id,
      status: "in_progress",
      startedAt: new Date().toISOString(),
      finishedAt: null,
      results: new Map(),
    };
    store.attempts.push(attempt);
    return ok(toPublicAttempt(attempt), 201);
  }

  const finishMatch = /^\/attempts\/([^/]+)\/finish$/.exec(path);
  if (method === "POST" && finishMatch) {
    const user = resolveUser(store, request.accessToken);
    if (!user) {
      return unauthorized();
    }
    const attemptId = safeDecode(finishMatch[1]);
    const attempt = store.attempts.find(
      (item) => item.id === attemptId && item.studentId === user.id,
    );
    if (!attempt) {
      return fail(404, "attempt_not_found", "Попытка не найдена");
    }
    if (attempt.status !== "finished") {
      attempt.status = "finished";
      attempt.finishedAt = new Date().toISOString();
    }
    return ok(toAttemptResult(attempt));
  }

  return fail(404, "not_found", "Такой запрос не поддерживается мок-API");
}
