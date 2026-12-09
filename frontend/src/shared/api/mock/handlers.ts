import type { HttpMethod } from "../transport";
import type { ApiEnvelope, AuthSession, Role } from "../types";
import type {
  AdminAuditEntry,
  AdminClassList,
  AdminUser,
  AdminUserList,
  LlmProvider,
  LlmProviderList,
  ProviderKind,
  ProviderQuota,
  QuotaList,
} from "../adminTypes";
import type { ReviewAssistResult } from "../aiTypes";
import type {
  Attempt,
  AttemptAnswer,
  AttemptResult,
  CheckResult,
  VerdictKind,
} from "../lessonTypes";
import type {
  Assignment,
  AssignmentKind,
  ClassDashboard,
  CourseDetail,
  CourseLevel,
  CourseSummary,
  Progress,
  Submission,
  SubmissionStatus,
  ReviewVerdict,
} from "../schoolTypes";
import {
  createSeedDb,
  toProfile,
  type MockClassRecord,
  type MockDb,
  type MockUserRecord,
} from "./db";
import type { ClassOutRaw } from "../adapters";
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
  feedback: string;
  correctAnswer: unknown;
  solutionSteps: string[];
  payload: Record<string, unknown>;
}

/** Попытка в памяти мок-сервера: последние вердикты по заданиям урока. */
export interface MockAttemptRecord {
  id: string;
  lessonId: string;
  studentId: string;
  assignmentId: string | null;
  status: "in_progress" | "finished";
  startedAt: string;
  finishedAt: string | null;
  results: Map<string, MockAttemptExercise>;
}

export interface MockAssignmentRecord {
  id: string;
  classId: string;
  lessonId: string;
  kind: AssignmentKind;
  dueAt: string | null;
  createdAt: string;
}

export interface MockSubmissionRecord {
  id: string;
  studentId: string;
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

export interface MockProgressRecord {
  studentId: string;
  lessonId: string;
  lessonSlug: string;
  lessonTitle: string;
  mastery: number;
  attemptsCount: number;
  lastActivityAt: string;
}

export interface MockProviderRecord {
  id: string;
  kind: ProviderKind;
  name: string;
  baseUrl: string;
  model: string;
  /** Сырой ключ живёт только в памяти мока; наружу отдаётся маска. */
  apiKey: string;
  enabled: boolean;
  priority: number;
  monthlyBudgetRub: number;
  monthlyTokenLimit: number;
  extra: Record<string, unknown>;
  createdAt: string;
  updatedAt: string;
}

export interface MockUsageRecord {
  providerId: string;
  tokensIn: number;
  tokensOut: number;
  calls: number;
  costRub: number;
}

export interface MockStore {
  db: MockDb;
  accessTokens: Map<string, string>;
  refreshTokens: Map<string, string>;
  attempts: MockAttemptRecord[];
  assignments: MockAssignmentRecord[];
  submissions: MockSubmissionRecord[];
  progress: MockProgressRecord[];
  providers: MockProviderRecord[];
  usage: MockUsageRecord[];
  audit: AdminAuditEntry[];
  readRefreshToken(): string | null;
  saveRefresh(value: PersistedRefresh): void;
  clearRefresh(): void;
}

export interface MockRequest {
  method: HttpMethod;
  /** Путь без базы API, например `/auth/login`. */
  path: string;
  query?: URLSearchParams;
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

/** Демо-данные админки S-19b: провайдеры, расход и аудит. */
function createAdminSeed(): {
  providers: MockProviderRecord[];
  usage: MockUsageRecord[];
  audit: AdminAuditEntry[];
} {
  const now = Date.now();
  const iso = (days: number, hours = 0): string =>
    new Date(now - days * 24 * 3600 * 1000 - hours * 3600 * 1000).toISOString();
  const providers: MockProviderRecord[] = [
    {
      id: "p-openai",
      kind: "openai",
      name: "OpenAI GPT-4o mini",
      baseUrl: "https://api.openai.com/v1",
      model: "gpt-4o-mini",
      apiKey: "sk-demo-openai-1234",
      enabled: true,
      priority: 10,
      monthlyBudgetRub: 1000,
      monthlyTokenLimit: 2_000_000,
      extra: {},
      createdAt: iso(20),
      updatedAt: iso(2),
    },
    {
      id: "p-yandex",
      kind: "yandexgpt",
      name: "YandexGPT Pro",
      baseUrl: "https://llm.api.cloud.yandex.net/v1",
      model: "yandexgpt/latest",
      apiKey: "yandex-demo-key-5678",
      enabled: true,
      priority: 20,
      monthlyBudgetRub: 3000,
      monthlyTokenLimit: 100_000,
      extra: { folderId: "b1gdemo0000000000000" },
      createdAt: iso(18),
      updatedAt: iso(1),
    },
    {
      id: "p-local",
      kind: "ollama",
      name: "Ollama локальный",
      baseUrl: "http://localhost:11434/v1",
      model: "llama3.1",
      apiKey: "",
      enabled: false,
      priority: 100,
      monthlyBudgetRub: 0,
      monthlyTokenLimit: 0,
      extra: {},
      createdAt: iso(12),
      updatedAt: iso(5),
    },
  ];
  const usage: MockUsageRecord[] = [
    {
      providerId: "p-openai",
      tokensIn: 120_000,
      tokensOut: 45_000,
      calls: 320,
      costRub: 850,
    },
    {
      providerId: "p-yandex",
      tokensIn: 90_000,
      tokensOut: 30_000,
      calls: 140,
      costRub: 420,
    },
    {
      providerId: "p-local",
      tokensIn: 0,
      tokensOut: 0,
      calls: 0,
      costRub: 0,
    },
  ];
  const audit: AdminAuditEntry[] = [
    {
      id: "aud-5",
      actorId: "u-admin",
      action: "admin.provider.updated",
      target: "p-yandex",
      at: iso(0, 3),
      meta: { providerId: "p-yandex", enabled: true },
    },
    {
      id: "aud-4",
      actorId: "u-admin",
      action: "admin.quota.updated",
      target: "p-openai",
      at: iso(0, 5),
      meta: { providerId: "p-openai", monthlyBudgetRub: 1000 },
    },
    {
      id: "aud-3",
      actorId: "u-admin",
      action: "admin.provider.key_rotated",
      target: "p-yandex",
      at: iso(1),
      meta: { providerId: "p-yandex" },
    },
    {
      id: "aud-2",
      actorId: "u-admin",
      action: "admin.provider.created",
      target: "p-openai",
      at: iso(2),
      meta: { providerId: "p-openai", kind: "openai" },
    },
    {
      id: "aud-1",
      actorId: "u-admin",
      action: "admin.user.updated",
      target: "u-masha",
      at: iso(3),
      meta: { userId: "u-masha", isActive: true },
    },
  ];
  return { providers, usage, audit };
}

/** Создаёт изолированное состояние мока (новая вкладка/тест — свой мир). */
export function createMockStore(): MockStore {
  const db = createSeedDb();
  const accessTokens = new Map<string, string>();
  const refreshTokens = new Map<string, string>();
  const admin = createAdminSeed();

  const persisted = readPersistedRefresh();
  if (persisted) {
    refreshTokens.set(persisted.token, persisted.userId);
  }

  return {
    db,
    accessTokens,
    refreshTokens,
    attempts: [],
    submissions: [],
    progress: [
      {
        studentId: "u-masha",
        lessonId: MOCK_LESSON_ID,
        lessonSlug: MOCK_LESSON_ID,
        lessonTitle: "Счёт от 1 до 10. Сложение в пределах 10",
        mastery: 0.85,
        attemptsCount: 2,
        lastActivityAt: new Date(Date.now() - 60 * 60 * 1000).toISOString(),
      },
      {
        studentId: "u-masha",
        lessonId: "rus-g1-u1-l01",
        lessonSlug: "rus-g1-u1-l01",
        lessonTitle: "Русский язык: звуки и буквы",
        mastery: 0.4,
        attemptsCount: 1,
        lastActivityAt: new Date(Date.now() - 3 * 24 * 3600 * 1000).toISOString(),
      },
      {
        studentId: "u-masha",
        lessonId: "lit-g1-u1-l01",
        lessonSlug: "lit-g1-u1-l01",
        lessonTitle: "Литература: сказки и рассказы",
        mastery: 0.9,
        attemptsCount: 2,
        lastActivityAt: new Date(Date.now() - 4 * 24 * 3600 * 1000).toISOString(),
      },
    ],
    assignments: [
      {
        id: "asg-demo-1",
        classId: "c-1a",
        lessonId: MOCK_LESSON_ID,
        kind: "homework",
        dueAt: new Date(Date.now() + 7 * 24 * 3600 * 1000).toISOString(),
        createdAt: new Date().toISOString(),
      },
      {
        id: "asg-demo-2",
        classId: "c-1a",
        lessonId: MOCK_LESSON_ID,
        kind: "classwork",
        dueAt: new Date(Date.now() + 2 * 24 * 3600 * 1000).toISOString(),
        createdAt: new Date(Date.now() - 1000).toISOString(),
      },
      {
        id: "asg-demo-3",
        classId: "c-1a",
        lessonId: MOCK_LESSON_ID,
        kind: "homework",
        dueAt: new Date(Date.now() - 24 * 3600 * 1000).toISOString(),
        createdAt: new Date(Date.now() - 2000).toISOString(),
      },
    ],
    providers: admin.providers,
    usage: admin.usage,
    audit: admin.audit,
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
  const lesson = buildMockLesson();
  return {
    id: attempt.id,
    lessonId: attempt.lessonId,
    lessonSlug: lesson.id,
    lessonTitle: lesson.title,
    assignmentId: attempt.assignmentId,
    status: attempt.status,
    startedAt: attempt.startedAt,
    finishedAt: attempt.finishedAt,
  };
}

function roundScore(value: number): number {
  return Math.round((value + Number.EPSILON) * 10_000) / 10_000;
}

function toAttemptResult(attempt: MockAttemptRecord): AttemptResult {
  let score = 0;
  let maxScore = 0;
  const answers: AttemptAnswer[] = [];
  for (const [exerciseId, saved] of attempt.results) {
    score += saved.score;
    maxScore += saved.maxScore;
    answers.push({
      exerciseId,
      verdict: saved.verdict,
      score: saved.score,
      maxScore: saved.maxScore,
      hintsUsed: saved.hintsUsed,
      feedback: saved.feedback,
      payload: saved.payload,
      correctAnswer: null,
      // Разбор раскрывается только после finish (SPEC § 3, CONTENT_MODEL § 4).
      solutionSteps: attempt.status === "finished" ? mockSolutionSteps(exerciseId) : [],
    });
  }
  return {
    ...toPublicAttempt(attempt),
    score: roundScore(score),
    maxScore: roundScore(maxScore),
    answers,
  };
}

function toClassOut(store: MockStore, cls: MockClassRecord): ClassOutRaw {
  return {
    id: cls.id,
    name: cls.name,
    grade: cls.grade,
    schoolYear: "2026/2027",
    ownerTeacherId: cls.teacherId,
    inviteCode: cls.inviteCode,
    memberCount: store.db.memberships.filter((item) => item.classId === cls.id).length,
    createdAt: cls.createdAt,
  };
}

function studentClassIds(store: MockStore, studentId: string): string[] {
  return store.db.memberships
    .filter((item) => item.studentId === studentId)
    .map((item) => item.classId);
}

function classMemberIds(store: MockStore, classId: string): string[] {
  return store.db.memberships
    .filter((item) => item.classId === classId)
    .map((item) => item.studentId);
}

function toAssignment(
  store: MockStore,
  record: MockAssignmentRecord,
  studentId?: string,
): Assignment {
  const lesson = buildMockLesson();
  const memberIds = classMemberIds(store, record.classId);
  const finished = store.attempts.filter(
    (attempt) =>
      attempt.assignmentId === record.id &&
      attempt.status === "finished" &&
      (studentId ? attempt.studentId === studentId : memberIds.includes(attempt.studentId)),
  );
  const completed = studentId
    ? finished.some((attempt) => attempt.studentId === studentId)
    : finished.length > 0;
  const now = Date.now();
  const overdue = record.dueAt !== null && new Date(record.dueAt).getTime() < now;
  const status = studentId
    ? completed
      ? "completed"
      : overdue
        ? "overdue"
        : "pending"
    : "active";
  return {
    id: record.id,
    classId: record.classId,
    lessonId: record.lessonId,
    lessonSlug: lesson.id,
    lessonTitle: lesson.title,
    kind: record.kind,
    dueAt: record.dueAt,
    createdAt: record.createdAt,
    completedCount: studentId
      ? completed
        ? 1
        : 0
      : new Set(finished.map((attempt) => attempt.studentId)).size,
    memberCount: memberIds.length,
    status,
  };
}

function toSubmission(record: MockSubmissionRecord): Submission {
  const student = record.studentId;
  return {
    id: record.id,
    studentId: record.studentId,
    studentName: student === "u-masha" ? "Маша" : student === "u-petya" ? "Петя" : student,
    attemptId: record.attemptId,
    exerciseId: record.exerciseId,
    originalName: record.originalName,
    mime: record.mime,
    sizeBytes: record.sizeBytes,
    status: record.status,
    verdict: record.verdict,
    teacherComment: record.teacherComment,
    createdAt: record.createdAt,
    reviewedAt: record.reviewedAt,
    reviewedBy: record.reviewedBy,
    signedUrl: record.signedUrl,
    expiresIn: record.expiresIn,
  };
}

function toDashboard(store: MockStore, cls: MockClassRecord): ClassDashboard {
  const members = classMemberIds(store, cls.id);
  const students = members.map((studentId) => {
    const user = store.db.users.find((item) => item.id === studentId);
    const attempts = store.attempts.filter(
      (attempt) => attempt.studentId === studentId && attempt.status === "finished",
    );
    const mastery = attempts.length
      ? attempts.reduce((sum, attempt) => {
          const res = toAttemptResult(attempt);
          return sum + (res.maxScore > 0 ? res.score / res.maxScore : 0);
        }, 0) / attempts.length
      : 0;
    return {
      studentId,
      displayName: user?.displayName ?? studentId,
      joinedAt: cls.createdAt,
      consentStatus: "granted",
      attemptsCount: attempts.length,
      masteryAvg: roundScore(mastery),
      lastActivityAt: attempts.length > 0 ? attempts[attempts.length - 1].startedAt : null,
    };
  });
  const average = students.length
    ? roundScore(students.reduce((sum, item) => sum + item.masteryAvg, 0) / students.length)
    : 0;
  return {
    classId: cls.id,
    className: cls.name,
    memberCount: students.length,
    consentsGranted: students.length,
    consentsPending: 0,
    assignmentsCount: store.assignments.filter((item) => item.classId === cls.id).length,
    averageMastery: average,
    activeStudents: students.filter((item) => item.attemptsCount > 0).length,
    students,
  };
}

function toProgress(store: MockStore, studentId: string): Progress {
  const seeded = store.progress.filter((item) => item.studentId === studentId);
  const attempts = store.attempts.filter(
    (attempt) => attempt.studentId === studentId && attempt.status === "finished",
  );
  const lesson = buildMockLesson();
  const bySlug = new Map<string, Progress["items"][number]>();
  for (const item of seeded) {
    bySlug.set(item.lessonSlug, {
      lessonId: item.lessonId,
      lessonSlug: item.lessonSlug,
      lessonTitle: item.lessonTitle,
      mastery: item.mastery,
      attemptsCount: item.attemptsCount,
      lastActivityAt: item.lastActivityAt,
    });
  }
  for (const attempt of attempts) {
    const result = toAttemptResult(attempt);
    bySlug.set(lesson.id, {
      lessonId: attempt.lessonId,
      lessonSlug: lesson.id,
      lessonTitle: lesson.title,
      mastery: result.maxScore > 0 ? roundScore(result.score / result.maxScore) : 0,
      attemptsCount: 1,
      lastActivityAt: attempt.finishedAt ?? attempt.startedAt,
    });
  }
  const items = [...bySlug.values()].sort(
    (first, second) =>
      new Date(second.lastActivityAt).getTime() - new Date(first.lastActivityAt).getTime(),
  );
  const average = items.length
    ? roundScore(items.reduce((sum, item) => sum + item.mastery, 0) / items.length)
    : 0;
  return { studentId, items, total: items.length, averageMastery: average };
}

function toAdminUser(user: MockUserRecord): AdminUser {
  return {
    id: user.id,
    role: user.role,
    displayName: user.displayName,
    email: user.email,
    login: user.login ?? null,
    isActive: user.isActive,
    createdAt: user.createdAt,
  };
}

const PROVIDER_KINDS: ProviderKind[] = [
  "openai",
  "ollama",
  "lmstudio",
  "yandexgpt",
  "gigachat",
];

const ADMIN_ROLES: Role[] = ["student", "teacher", "parent", "admin"];

/** Маска write-only ключа: `sk-***last4`, полный ключ не покидает мок. */
function maskApiKey(raw: string): string {
  if (!raw) {
    return "";
  }
  const last4 = raw.slice(-4);
  return `sk-***${last4}`;
}

function toLlmProvider(record: MockProviderRecord): LlmProvider {
  return {
    id: record.id,
    kind: record.kind,
    name: record.name,
    baseUrl: record.baseUrl,
    model: record.model,
    apiKeyMasked: maskApiKey(record.apiKey),
    enabled: record.enabled,
    priority: record.priority,
    monthlyBudgetRub: record.monthlyBudgetRub,
    monthlyTokenLimit: record.monthlyTokenLimit,
    extra: record.extra,
    createdAt: record.createdAt,
    updatedAt: record.updatedAt,
  };
}

function toProviderQuota(store: MockStore, provider: MockProviderRecord): ProviderQuota {
  const usage = store.usage.find((item) => item.providerId === provider.id);
  const tokensIn = usage?.tokensIn ?? 0;
  const tokensOut = usage?.tokensOut ?? 0;
  const tokensTotal = tokensIn + tokensOut;
  const costRub = usage?.costRub ?? 0;
  return {
    providerId: provider.id,
    providerName: provider.name,
    tokensIn,
    tokensOut,
    tokensTotal,
    costRub,
    calls: usage?.calls ?? 0,
    budgetLimitRub: provider.monthlyBudgetRub,
    budgetRemainingRub: Math.max(0, provider.monthlyBudgetRub - costRub),
    tokenLimit: provider.monthlyTokenLimit,
    tokensRemaining: Math.max(0, provider.monthlyTokenLimit - tokensTotal),
    overBudget:
      (provider.monthlyBudgetRub > 0 && costRub > provider.monthlyBudgetRub) ||
      (provider.monthlyTokenLimit > 0 && tokensTotal > provider.monthlyTokenLimit),
  };
}

function pushAudit(
  store: MockStore,
  actorId: string,
  action: string,
  target: string,
  meta: Record<string, unknown>,
): void {
  store.audit.unshift({
    id: `aud-${makeToken("access")}`,
    actorId,
    action,
    target,
    at: new Date().toISOString(),
    meta,
  });
}

function numberField(body: Record<string, unknown>, key: string): number | undefined {
  const value = body[key];
  if (value === undefined) {
    return undefined;
  }
  const parsed = Number(value);
  return Number.isFinite(parsed) ? parsed : Number.NaN;
}

function adminOnly(store: MockStore, accessToken: string | null): MockUserRecord | MockResult {
  const user = resolveUser(store, accessToken);
  if (!user) {
    return unauthorized();
  }
  if (user.role !== "admin") {
    return fail(403, "forbidden", "Админ-панель доступна только администратору");
  }
  return user;
}

function isMockResult(value: MockUserRecord | MockResult): value is MockResult {
  return "envelope" in value;
}

function clampLimit(raw: string | null | undefined, fallback: number): number {
  if (raw === null || raw === undefined || raw.trim() === "") {
    return fallback;
  }
  const parsed = Number(raw);
  if (!Number.isFinite(parsed)) {
    return fallback;
  }
  return Math.min(Math.max(Math.trunc(parsed), 1), 100);
}

function clampOffset(raw: string | null | undefined): number {
  const parsed = Number(raw);
  return Number.isFinite(parsed) && parsed > 0 ? Math.trunc(parsed) : 0;
}

function readExtra(value: unknown): Record<string, unknown> | null {
  if (value === undefined) {
    return {};
  }
  if (typeof value !== "object" || value === null || Array.isArray(value)) {
    return null;
  }
  return value as Record<string, unknown>;
}

const MOCK_COURSE_ID = "course-math-1";
const MOCK_ADVANCED_COURSE_ID = "course-math-7-advanced";

const MOCK_DUE_SOON = new Date(Date.now() + 7 * 24 * 3600 * 1000).toISOString();

const ADVANCED_LESSONS = [
  "Что такое доказательство",
  "Прямое доказательство",
  "Обратное доказательство",
  "Метод от противного",
  "Разбор задач",
].map((title, index) => ({
  id: `adv-7-proof-${String(index + 1).padStart(2, "0")}`,
  slug: `adv-7-proof-${String(index + 1).padStart(2, "0")}`,
  title,
}));

/** 29 base-курсов (math/rus 1–11, лит 5–11) + 1 advanced (math 7). */
function buildCourseCatalog(): CourseSummary[] {
  const base: CourseSummary[] = [];
  const subjects: Array<{ key: string; title: string; grades: number[] }> = [
    { key: "math", title: "Математика", grades: [1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11] },
    { key: "russian", title: "Русский язык", grades: [1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11] },
    { key: "literature", title: "Литература", grades: [5, 6, 7, 8, 9, 10, 11] },
  ];
  for (const subject of subjects) {
    for (const grade of subject.grades) {
      base.push({
        id: `course-${subject.key}-${grade}`,
        subject: subject.key,
        grade,
        level: "base",
        version: "v1",
        title: `${subject.title}, ${grade} класс`,
        unitsCount: 1,
        lessonsCount: 1,
      });
    }
  }
  return [
    ...base,
    {
      id: MOCK_ADVANCED_COURSE_ID,
      subject: "math",
      grade: 7,
      level: "advanced",
      version: "v1",
      title: "Математика, 7 класс (углублённый)",
      unitsCount: 1,
      lessonsCount: ADVANCED_LESSONS.length,
    },
  ];
}

function toCourseSummaries(level?: CourseLevel): CourseSummary[] {
  const courses = buildCourseCatalog();
  return level ? courses.filter((course) => course.level === level) : courses;
}

function toCourseDetail(courseId: string): CourseDetail | null {
  const summary = buildCourseCatalog().find((course) => course.id === courseId);
  if (!summary) {
    return null;
  }
  if (courseId === MOCK_COURSE_ID) {
    const lesson = buildMockLesson();
    return {
      ...summary,
      units: [
        {
          id: "unit-1",
          slug: lesson.unit,
          order: 1,
          title: "Числа от 1 до 10",
          lessons: [{ id: lesson.id, slug: lesson.id, title: lesson.title }],
        },
      ],
    };
  }
  if (summary.level === "advanced") {
    return {
      ...summary,
      units: [
        {
          id: "unit-advanced-proof",
          slug: "proof-basics",
          order: 1,
          title: "Основы доказательств",
          lessons: ADVANCED_LESSONS,
        },
      ],
    };
  }
  return {
    ...summary,
    units: [
      {
        id: `unit-${summary.id}`,
        slug: `${summary.id}-unit-1`,
        order: 1,
        title: "Основной курс",
        lessons: [
          {
            id: `${summary.id}-l01`,
            slug: `${summary.id}-l01`,
            title: "Вводный урок",
          },
        ],
      },
    ],
  };
}

export const MOCK_ASSIGNMENT_DUE = MOCK_DUE_SOON;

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
      isActive: true,
      createdAt: new Date().toISOString(),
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
    if (!user.isActive) {
      return fail(403, "forbidden", "Учётная запись отключена администратором");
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

  if (method === "GET" && (path === "/me" || path === "/auth/me")) {
    const user = resolveUser(store, request.accessToken);
    return user ? ok(toProfile(user)) : unauthorized();
  }

  // --- Админка S-19a/S-19b ---

  if (method === "GET" && path === "/admin/users") {
    const admin = adminOnly(store, request.accessToken);
    if (isMockResult(admin)) {
      return admin;
    }
    const role = request.query?.get("role") ?? "";
    const q = (request.query?.get("q") ?? "").trim().toLowerCase();
    if (role && !ADMIN_ROLES.includes(role as Role)) {
      return fail(422, "validation_error", "Неизвестная роль");
    }
    const filtered = store.db.users.filter((user) => {
      if (role && user.role !== role) {
        return false;
      }
      if (!q) {
        return true;
      }
      return (
        user.displayName.toLowerCase().includes(q) ||
        (user.email ?? "").toLowerCase().includes(q) ||
        (user.login ?? "").toLowerCase().includes(q)
      );
    });
    const limit = clampLimit(request.query?.get("limit"), 20);
    const offset = clampOffset(request.query?.get("offset"));
    const items = filtered.slice(offset, offset + limit).map(toAdminUser);
    const result: AdminUserList = { items, total: filtered.length, limit, offset };
    return ok(result);
  }

  const adminUserMatch = /^\/admin\/users\/([^/]+)$/.exec(path);
  if (method === "PATCH" && adminUserMatch) {
    const admin = adminOnly(store, request.accessToken);
    if (isMockResult(admin)) {
      return admin;
    }
    const targetId = safeDecode(adminUserMatch[1]);
    const target = store.db.users.find((user) => user.id === targetId);
    if (!target) {
      return fail(404, "user_not_found", "Пользователь не найден");
    }
    if (target.id === admin.id) {
      return fail(403, "self_protection", "Нельзя изменить собственную учётную запись");
    }
    const body = asRecord(request.body);
    const changes: Record<string, unknown> = {};
    if (body.role !== undefined) {
      const role = str(body, "role");
      if (!ADMIN_ROLES.includes(role as Role)) {
        return fail(422, "validation_error", "Неизвестная роль");
      }
      target.role = role as Role;
      changes.role = role;
    }
    if (body.isActive !== undefined) {
      if (typeof body.isActive !== "boolean") {
        return fail(422, "validation_error", "isActive — логическое значение");
      }
      target.isActive = body.isActive;
      changes.isActive = body.isActive;
    }
    if (Object.keys(changes).length === 0) {
      return fail(422, "validation_error", "Нет полей для изменения");
    }
    pushAudit(store, admin.id, "admin.user.updated", target.id, {
      userId: target.id,
      ...changes,
    });
    return ok(toAdminUser(target));
  }

  if (method === "GET" && path === "/admin/classes") {
    const admin = adminOnly(store, request.accessToken);
    if (isMockResult(admin)) {
      return admin;
    }
    const items = store.db.classes.map((cls) => ({
      id: cls.id,
      name: cls.name,
      grade: cls.grade,
      ownerTeacherId: cls.teacherId,
      memberCount: store.db.memberships.filter(
        (membership) => membership.classId === cls.id,
      ).length,
    }));
    const result: AdminClassList = { items, total: items.length };
    return ok(result);
  }

  if (method === "GET" && path === "/admin/providers") {
    const admin = adminOnly(store, request.accessToken);
    if (isMockResult(admin)) {
      return admin;
    }
    const items = store.providers
      .slice()
      .sort((first, second) => first.priority - second.priority)
      .map(toLlmProvider);
    const result: LlmProviderList = { items, total: items.length };
    return ok(result);
  }

  if (method === "POST" && path === "/admin/providers") {
    const admin = adminOnly(store, request.accessToken);
    if (isMockResult(admin)) {
      return admin;
    }
    const body = asRecord(request.body);
    const kind = str(body, "kind");
    if (!PROVIDER_KINDS.includes(kind as ProviderKind)) {
      return fail(422, "invalid_provider_kind", "Неизвестный тип провайдера");
    }
    const name = str(body, "name").trim();
    const baseUrl = str(body, "baseUrl").trim();
    const model = str(body, "model").trim();
    if (name.length < 2) {
      return fail(422, "validation_error", "Название — не короче 2 символов");
    }
    if (!/^https?:\/\//.test(baseUrl)) {
      return fail(422, "invalid_provider_url", "Укажите http(s)-адрес");
    }
    if (!model) {
      return fail(422, "validation_error", "Укажите модель");
    }
    const extra = readExtra(body.extra);
    if (!extra) {
      return fail(422, "validation_error", "extra должен быть JSON-объектом");
    }
    const budget = numberField(body, "monthlyBudgetRub");
    const tokens = numberField(body, "monthlyTokenLimit");
    if (
      (budget !== undefined && (!Number.isFinite(budget) || budget < 0)) ||
      (tokens !== undefined && (!Number.isFinite(tokens) || tokens < 0))
    ) {
      return fail(422, "validation_error", "Лимиты не могут быть отрицательными");
    }
    const now = new Date().toISOString();
    const provider: MockProviderRecord = {
      id: `p-${makeToken("access")}`,
      kind: kind as ProviderKind,
      name,
      baseUrl,
      model,
      apiKey: str(body, "apiKey"),
      enabled: body.enabled === undefined ? true : body.enabled === true,
      priority: Number.isInteger(Number(body.priority)) ? Number(body.priority) : 100,
      monthlyBudgetRub: budget ?? 0,
      monthlyTokenLimit: tokens ?? 0,
      extra,
      createdAt: now,
      updatedAt: now,
    };
    store.providers.push(provider);
    store.usage.push({
      providerId: provider.id,
      tokensIn: 0,
      tokensOut: 0,
      calls: 0,
      costRub: 0,
    });
    pushAudit(store, admin.id, "admin.provider.created", provider.id, {
      providerId: provider.id,
      kind: provider.kind,
    });
    return ok(toLlmProvider(provider), 201);
  }

  const adminProviderMatch = /^\/admin\/providers\/([^/]+)$/.exec(path);
  if ((method === "PUT" || method === "DELETE") && adminProviderMatch) {
    const admin = adminOnly(store, request.accessToken);
    if (isMockResult(admin)) {
      return admin;
    }
    const providerId = safeDecode(adminProviderMatch[1]);
    const provider = store.providers.find((item) => item.id === providerId);
    if (!provider) {
      return fail(404, "provider_not_found", "Провайдер не найден");
    }

    if (method === "DELETE") {
      provider.enabled = false;
      provider.updatedAt = new Date().toISOString();
      pushAudit(store, admin.id, "admin.provider.updated", provider.id, {
        providerId: provider.id,
        enabled: false,
        softDeleted: true,
      });
      return ok(toLlmProvider(provider));
    }

    const body = asRecord(request.body);
    let keyRotated = false;
    if (Object.prototype.hasOwnProperty.call(body, "apiKey")) {
      const apiKey = str(body, "apiKey");
      if (apiKey.trim() === "") {
        return fail(422, "validation_error", "Ключ не может быть пустым");
      }
      provider.apiKey = apiKey;
      keyRotated = true;
    }
    if (body.kind !== undefined) {
      const kind = str(body, "kind");
      if (!PROVIDER_KINDS.includes(kind as ProviderKind)) {
        return fail(422, "invalid_provider_kind", "Неизвестный тип провайдера");
      }
      provider.kind = kind as ProviderKind;
    }
    if (body.name !== undefined) {
      const name = str(body, "name").trim();
      if (name.length < 2) {
        return fail(422, "validation_error", "Название — не короче 2 символов");
      }
      provider.name = name;
    }
    if (body.baseUrl !== undefined) {
      const baseUrl = str(body, "baseUrl").trim();
      if (!/^https?:\/\//.test(baseUrl)) {
        return fail(422, "invalid_provider_url", "Укажите http(s)-адрес");
      }
      provider.baseUrl = baseUrl;
    }
    if (body.model !== undefined) {
      const model = str(body, "model").trim();
      if (!model) {
        return fail(422, "validation_error", "Укажите модель");
      }
      provider.model = model;
    }
    if (body.enabled !== undefined) {
      provider.enabled = body.enabled === true;
    }
    if (body.priority !== undefined) {
      const priority = Number(body.priority);
      if (!Number.isInteger(priority) || priority < 0) {
        return fail(422, "validation_error", "Приоритет — целое неотрицательное число");
      }
      provider.priority = priority;
    }
    const budget = numberField(body, "monthlyBudgetRub");
    const tokens = numberField(body, "monthlyTokenLimit");
    if (
      (budget !== undefined && (!Number.isFinite(budget) || budget < 0)) ||
      (tokens !== undefined && (!Number.isFinite(tokens) || tokens < 0))
    ) {
      return fail(422, "validation_error", "Лимиты не могут быть отрицательными");
    }
    if (budget !== undefined) {
      provider.monthlyBudgetRub = budget;
    }
    if (tokens !== undefined) {
      provider.monthlyTokenLimit = tokens;
    }
    if (body.extra !== undefined) {
      const extra = readExtra(body.extra);
      if (!extra) {
        return fail(422, "validation_error", "extra должен быть JSON-объектом");
      }
      provider.extra = extra;
    }
    provider.updatedAt = new Date().toISOString();
    pushAudit(
      store,
      admin.id,
      keyRotated ? "admin.provider.key_rotated" : "admin.provider.updated",
      provider.id,
      keyRotated ? { providerId: provider.id } : { providerId: provider.id },
    );
    return ok(toLlmProvider(provider));
  }

  if (method === "GET" && path === "/admin/quotas") {
    const admin = adminOnly(store, request.accessToken);
    if (isMockResult(admin)) {
      return admin;
    }
    const items = store.providers
      .slice()
      .sort((first, second) => first.priority - second.priority)
      .map((provider) => toProviderQuota(store, provider));
    const now = new Date();
    const periodStart = new Date(
      Date.UTC(now.getUTCFullYear(), now.getUTCMonth(), 1),
    ).toISOString();
    const result: QuotaList = { items, total: items.length, periodStart };
    return ok(result);
  }

  const adminQuotaMatch = /^\/admin\/quotas\/([^/]+)$/.exec(path);
  if (method === "PUT" && adminQuotaMatch) {
    const admin = adminOnly(store, request.accessToken);
    if (isMockResult(admin)) {
      return admin;
    }
    const providerId = safeDecode(adminQuotaMatch[1]);
    const provider = store.providers.find((item) => item.id === providerId);
    if (!provider) {
      return fail(404, "provider_not_found", "Провайдер не найден");
    }
    const body = asRecord(request.body);
    const budget = numberField(body, "monthlyBudgetRub");
    const tokens = numberField(body, "monthlyTokenLimit");
    if (
      (budget !== undefined && (!Number.isFinite(budget) || budget < 0)) ||
      (tokens !== undefined && (!Number.isFinite(tokens) || tokens < 0))
    ) {
      return fail(422, "validation_error", "Лимиты не могут быть отрицательными");
    }
    if (budget !== undefined) {
      provider.monthlyBudgetRub = budget;
    }
    if (tokens !== undefined) {
      provider.monthlyTokenLimit = tokens;
    }
    provider.updatedAt = new Date().toISOString();
    pushAudit(store, admin.id, "admin.quota.updated", provider.id, {
      providerId: provider.id,
      monthlyBudgetRub: provider.monthlyBudgetRub,
      monthlyTokenLimit: provider.monthlyTokenLimit,
    });
    return ok(toProviderQuota(store, provider));
  }

  if (method === "GET" && path === "/admin/audit") {
    const admin = adminOnly(store, request.accessToken);
    if (isMockResult(admin)) {
      return admin;
    }
    const action = request.query?.get("action") ?? "";
    const actorId = request.query?.get("actorId") ?? "";
    const filtered = store.audit.filter(
      (entry) =>
        (!action || entry.action === action) && (!actorId || entry.actorId === actorId),
    );
    const limit = clampLimit(request.query?.get("limit"), 20);
    const offset = clampOffset(request.query?.get("offset"));
    const items = filtered.slice(offset, offset + limit);
    return ok({ items, total: filtered.length, limit, offset });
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
    const items = classes.map((cls) => toClassOut(store, cls));
    return ok({ items, total: items.length });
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
    return ok(toClassOut(store, cls));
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
    return ok(toClassOut(store, cls));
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
    const lesson = buildMockLesson();
    return ok({
      id: lesson.id,
      slug: lesson.id,
      title: lesson.title,
      status: "published",
      schemaVersion: 1,
      content: lesson,
    });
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
        feedback: evaluation.result.feedback,
        correctAnswer: null,
        solutionSteps: [],
        payload: body,
      });
    }
    return ok(evaluation.result);
  }

  if (method === "POST" && path === "/attempts") {
    const user = resolveUser(store, request.accessToken);
    if (!user) {
      return unauthorized();
    }
    if (user.role !== "student") {
      return fail(403, "forbidden", "Начать попытку может только ученик");
    }
    const body = asRecord(request.body);
    const lessonId = str(body, "lessonId");
    if (lessonId !== MOCK_LESSON_ID) {
      return fail(404, "lesson_not_found", "Урок не найден");
    }
    const assignmentId = str(body, "assignmentId");
    if (assignmentId.length > 0) {
      const assignment = store.assignments.find((item) => item.id === assignmentId);
      if (!assignment) {
        return fail(404, "assignment_not_found", "Назначение не найдено");
      }
      if (!studentClassIds(store, user.id).includes(assignment.classId)) {
        return fail(403, "forbidden", "Назначение не относится к вашему классу");
      }
    }
    const attempt: MockAttemptRecord = {
      id: `attempt-${makeToken("access")}`,
      lessonId,
      studentId: user.id,
      assignmentId: assignmentId.length > 0 ? assignmentId : null,
      status: "in_progress",
      startedAt: new Date().toISOString(),
      finishedAt: null,
      results: new Map(),
    };
    store.attempts.push(attempt);
    return ok(toPublicAttempt(attempt), 201);
  }

  const answersMatch = /^\/attempts\/([^/]+)\/answers$/.exec(path);
  if (method === "POST" && answersMatch) {
    const user = resolveUser(store, request.accessToken);
    if (!user) {
      return unauthorized();
    }
    const attemptId = safeDecode(answersMatch[1]);
    const attempt = store.attempts.find(
      (item) => item.id === attemptId && item.studentId === user.id,
    );
    if (!attempt) {
      return fail(404, "attempt_not_found", "Попытка не найдена");
    }
    if (attempt.status === "finished") {
      return fail(409, "conflict", "Попытка уже завершена");
    }
    const body = asRecord(request.body);
    if (!Array.isArray(body.answers) || body.answers.length === 0) {
      return fail(422, "validation_error", "Нужен хотя бы один ответ");
    }
    const items: CheckResult[] = [];
    for (const rawAnswer of body.answers) {
      const answer = asRecord(rawAnswer);
      const exerciseId = str(answer, "exerciseId");
      const exercise = findMockExercise(exerciseId);
      if (!exercise) {
        return fail(404, "not_found", `Задание ${exerciseId} не найдено в уроке`);
      }
      const evaluation = evaluateAnswer(exercise, answer);
      if ("error" in evaluation) {
        return fail(422, "validation_error", evaluation.error);
      }
      const hintsUsed = Number(answer.hintsUsed ?? 0);
      attempt.results.set(exerciseId, {
        verdict: evaluation.result.verdict,
        score: evaluation.result.score,
        maxScore: evaluation.result.maxScore,
        hintsUsed,
        feedback: evaluation.result.feedback,
        correctAnswer: null,
        solutionSteps: [],
        payload: answer,
      });
      items.push({ ...evaluation.result, exerciseId });
    }
    return ok({ attemptId, items, total: items.length });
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

  const attemptMatch = /^\/attempts\/([^/]+)$/.exec(path);
  if (method === "GET" && attemptMatch) {
    const user = resolveUser(store, request.accessToken);
    if (!user) {
      return unauthorized();
    }
    const attemptId = safeDecode(attemptMatch[1]);
    const attempt = store.attempts.find((item) => item.id === attemptId);
    if (!attempt) {
      return fail(404, "attempt_not_found", "Попытка не найдена");
    }
    if (attempt.studentId !== user.id && user.role !== "teacher" && user.role !== "admin") {
      return fail(403, "forbidden", "Нет доступа к этой попытке");
    }
    return ok(toAttemptResult(attempt));
  }

  if (method === "GET" && path === "/assignments/my") {
    const user = resolveUser(store, request.accessToken);
    if (!user) {
      return unauthorized();
    }
    if (user.role !== "student") {
      return fail(403, "forbidden", "Мои задания доступны ученику");
    }
    const classIds = studentClassIds(store, user.id);
    const items = store.assignments
      .filter((item) => classIds.includes(item.classId))
      .map((item) => toAssignment(store, item, user.id));
    return ok({ items, total: items.length });
  }

  if (method === "POST" && path === "/assignments") {
    const user = resolveUser(store, request.accessToken);
    if (!user) {
      return unauthorized();
    }
    if (user.role !== "teacher") {
      return fail(403, "forbidden", "Назначать уроки может только учитель");
    }
    const body = asRecord(request.body);
    const classId = str(body, "classId");
    const lessonId = str(body, "lessonId");
    const kind = str(body, "kind") || "classwork";
    const cls = store.db.classes.find((item) => item.id === classId);
    if (!cls) {
      return fail(404, "class_not_found", "Класс не найден");
    }
    if (cls.teacherId !== user.id) {
      return fail(403, "forbidden", "Класс принадлежит другому учителю");
    }
    if (lessonId !== MOCK_LESSON_ID) {
      return fail(404, "lesson_not_published", "Урок не найден или не опубликован");
    }
    if (kind !== "classwork" && kind !== "homework") {
      return fail(422, "validation_error", "Вид назначения: classwork или homework");
    }
    const dueRaw = body.dueAt;
    const record: MockAssignmentRecord = {
      id: `asg-${makeToken("access")}`,
      classId,
      lessonId,
      kind,
      dueAt: typeof dueRaw === "string" && dueRaw.length > 0 ? dueRaw : null,
      createdAt: new Date().toISOString(),
    };
    store.assignments.push(record);
    return ok(toAssignment(store, record), 201);
  }

  const classAssignments = /^\/classes\/([^/]+)\/assignments$/.exec(path);
  if (method === "GET" && classAssignments) {
    const user = resolveUser(store, request.accessToken);
    if (!user) {
      return unauthorized();
    }
    const classId = safeDecode(classAssignments[1]);
    const cls = store.db.classes.find((item) => item.id === classId);
    if (!cls) {
      return fail(404, "class_not_found", "Класс не найден");
    }
    if (user.role !== "admin" && cls.teacherId !== user.id) {
      return fail(403, "forbidden", "Нет доступа к классу");
    }
    const items = store.assignments
      .filter((item) => item.classId === classId)
      .map((item) => toAssignment(store, item));
    return ok({ items, total: items.length });
  }

  const dashboardMatch = /^\/classes\/([^/]+)\/dashboard$/.exec(path);
  if (method === "GET" && dashboardMatch) {
    const user = resolveUser(store, request.accessToken);
    if (!user) {
      return unauthorized();
    }
    const classId = safeDecode(dashboardMatch[1]);
    const cls = store.db.classes.find((item) => item.id === classId);
    if (!cls) {
      return fail(404, "class_not_found", "Класс не найден");
    }
    if (user.role !== "admin" && cls.teacherId !== user.id) {
      return fail(403, "forbidden", "Нет доступа к классу");
    }
    return ok(toDashboard(store, cls));
  }

  if (method === "GET" && path === "/courses") {
    const user = resolveUser(store, request.accessToken);
    if (!user) {
      return unauthorized();
    }
    const rawLevel = request.query?.get("level") ?? "";
    if (rawLevel && rawLevel !== "base" && rawLevel !== "advanced") {
      return fail(422, "validation_error", "Уровень курса: base или advanced");
    }
    const items = toCourseSummaries(rawLevel ? (rawLevel as CourseLevel) : undefined);
    return ok({ items, total: items.length });
  }

  const courseMatch = /^\/courses\/([^/]+)$/.exec(path);
  if (method === "GET" && courseMatch) {
    const user = resolveUser(store, request.accessToken);
    if (!user) {
      return unauthorized();
    }
    const course = toCourseDetail(safeDecode(courseMatch[1]));
    if (!course) {
      return fail(404, "not_found", "Курс не найден");
    }
    return ok(course);
  }

  if (method === "GET" && path === "/progress/my") {
    const user = resolveUser(store, request.accessToken);
    if (!user) {
      return unauthorized();
    }
    if (user.role !== "student") {
      return fail(403, "forbidden", "Прогресс доступен ученику");
    }
    return ok(toProgress(store, user.id));
  }

  if (method === "POST" && path === "/submissions") {
    const user = resolveUser(store, request.accessToken);
    if (!user) {
      return unauthorized();
    }
    if (user.role !== "student") {
      return fail(403, "forbidden", "Загружать решения может только ученик");
    }
    const body = asRecord(request.body);
    const file = body.file as File | undefined;
    if (!file || typeof file.name !== "string") {
      return fail(422, "validation_error", "Файл не выбран");
    }
    const allowed = new Set([
      "image/jpeg",
      "image/png",
      "image/webp",
      "application/pdf",
    ]);
    if (!allowed.has(file.type)) {
      return fail(422, "invalid_file_type", "Подойдёт JPEG, PNG, WebP или PDF");
    }
    if (file.size > 10 * 1024 * 1024) {
      return fail(413, "file_too_large", "Файл больше 10 МБ");
    }
    const id = `sub-${makeToken("access")}`;
    let signedUrl = `mock://submissions/${id}`;
    if (file.type.startsWith("image/") && typeof URL !== "undefined") {
      if (typeof URL.createObjectURL === "function") {
        signedUrl = URL.createObjectURL(file);
      }
    }
    const submission: MockSubmissionRecord = {
      id,
      studentId: user.id,
      attemptId: str(body, "attemptId") || null,
      exerciseId: str(body, "exerciseId") || null,
      originalName: file.name,
      mime: file.type,
      sizeBytes: file.size,
      status: "uploaded",
      verdict: null,
      teacherComment: null,
      createdAt: new Date().toISOString(),
      reviewedAt: null,
      reviewedBy: null,
      signedUrl,
      expiresIn: 300,
    };
    store.submissions.push(submission);
    return ok(toSubmission(submission), 201);
  }

  if (method === "GET" && path === "/submissions") {
    const user = resolveUser(store, request.accessToken);
    if (!user) {
      return unauthorized();
    }
    if (user.role !== "teacher" && user.role !== "admin") {
      return fail(403, "forbidden", "Очередь ревью доступна учителю");
    }
    const status = request.query?.get("status") ?? "uploaded";
    const items = store.submissions
      .filter((item) => item.status === status)
      .map(toSubmission);
    return ok({ items, total: items.length, limit: 20, offset: 0 });
  }

  const submissionReview = /^\/submissions\/([^/]+)\/review$/.exec(path);
  if (method === "POST" && submissionReview) {
    const user = resolveUser(store, request.accessToken);
    if (!user) {
      return unauthorized();
    }
    if (user.role !== "teacher" && user.role !== "admin") {
      return fail(403, "forbidden", "Проверять решения может учитель");
    }
    const submissionId = safeDecode(submissionReview[1]);
    const record = store.submissions.find((item) => item.id === submissionId);
    if (!record) {
      return fail(404, "submission_not_found", "Загрузка не найдена");
    }
    const body = asRecord(request.body);
    const verdict = str(body, "verdict");
    if (verdict !== "accepted" && verdict !== "rejected") {
      return fail(422, "validation_error", "Вердикт: accepted или rejected");
    }
    record.verdict = verdict;
    record.status = verdict === "accepted" ? "reviewed" : "rejected";
    record.teacherComment = str(body, "comment") || null;
    record.reviewedAt = new Date().toISOString();
    record.reviewedBy = user.id;
    if (record.attemptId && record.exerciseId) {
      const attempt = store.attempts.find((item) => item.id === record.attemptId);
      const saved = attempt?.results.get(record.exerciseId);
      if (saved) {
        saved.verdict = verdict === "accepted" ? "correct" : "incorrect";
        saved.score = verdict === "accepted" ? saved.maxScore : 0;
        saved.feedback =
          verdict === "accepted"
            ? "Учитель принял работу."
            : "Учитель отклонил работу.";
      }
    }
    return ok(toSubmission(record));
  }

  const submissionMatch = /^\/submissions\/([^/]+)$/.exec(path);
  if (method === "GET" && submissionMatch) {
    const user = resolveUser(store, request.accessToken);
    if (!user) {
      return unauthorized();
    }
    const record = store.submissions.find(
      (item) => item.id === safeDecode(submissionMatch[1]),
    );
    if (!record) {
      return fail(404, "submission_not_found", "Загрузка не найдена");
    }
    if (
      record.studentId !== user.id &&
      user.role !== "teacher" &&
      user.role !== "admin"
    ) {
      return fail(403, "forbidden", "Нет доступа к загрузке");
    }
    return ok(toSubmission(record));
  }

  if (method === "POST" && path === "/ai/review-assist") {
    const user = resolveUser(store, request.accessToken);
    if (!user) {
      return unauthorized();
    }
    if (user.role !== "teacher" && user.role !== "admin") {
      return fail(403, "forbidden", "ИИ-анализ доступен учителю и администратору");
    }
    const body = asRecord(request.body);
    const submissionId = str(body, "submissionId");
    const record = store.submissions.find((item) => item.id === submissionId);
    if (!record) {
      return fail(404, "submission_not_found", "Загрузка не найдена");
    }
    const force = body.force === true;
    if (record.status !== "uploaded" && !(record.status === "reviewed" && force)) {
      return fail(409, "submission_not_ready", "Работа уже проверена; нужен force");
    }
    if (record.originalName.includes("ai-503")) {
      return fail(503, "ai_unavailable", "AI временно недоступен");
    }
    if (record.originalName.includes("ai-429")) {
      return fail(429, "rate_limited", "Слишком много запросов к AI");
    }
    const result: ReviewAssistResult = {
      analysis:
        "Работа выглядит аккуратной: ученик показал ход решения и не пропустил обязательные шаги. Проверьте оформление и объяснение ответа.",
      flags: [
        { code: "low_effort", confidence: 0.55 },
        { code: "plagiarism_suspected", confidence: 0.32 },
        { code: "ai_assistance_suspected", confidence: 0.24 },
        { code: "profile_mismatch", confidence: 0.4 },
      ],
      confidence: 0.62,
      provider: "mock-local",
    };
    return ok(result);
  }

  return fail(404, "not_found", "Такой запрос не поддерживается мок-API");
}
