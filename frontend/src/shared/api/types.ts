/** DTO и перечисления контрактов API (SPEC § 1–2, § 3). */

export type Role = "student" | "teacher" | "parent" | "admin";
export type AgeGroup = "child" | "teen" | "adult" | "unknown";

/** Единый конверт ответа SPEC § 1: `{ success, data, message }`. */
export interface ApiEnvelope<T> {
  success: boolean;
  data: T | null;
  message: string | null;
}

/** Машинный код ошибки живёт в `data`, человекочитаемый текст — в `message`. */
export interface ApiErrorData {
  code: string;
}

export interface UserProfile {
  id: string;
  role: Role;
  displayName: string;
  email: string | null;
  ageGroup: AgeGroup;
}

/** Ответ успешной аутентификации (access — Bearer, refresh — HttpOnly-cookie). */
export interface AuthSession {
  accessToken: string;
  tokenType: "bearer";
  user: UserProfile;
}

export interface RegisterPayload {
  role: "teacher" | "parent";
  email: string;
  password: string;
  displayName: string;
}

export interface EmailLoginPayload {
  email: string;
  password: string;
}

/** Ученик входит без email: код класса + логин + пароль (ADR-005). */
export interface StudentLoginPayload {
  inviteCode: string;
  login: string;
  password: string;
}

export interface ClassSummary {
  id: string;
  name: string;
  grade: number;
  inviteCode: string;
  teacherId: string;
  memberCount: number;
  createdAt: string;
}

export interface CreateClassPayload {
  name: string;
  grade: number;
}

export interface JoinClassPayload {
  inviteCode: string;
}

/** Конверт пагинации SPEC § 1. */
export interface Paginated<T> {
  items: T[];
  total: number;
  limit: number;
  offset: number;
}
