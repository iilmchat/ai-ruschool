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
  login?: string | null;
  ageGroup: AgeGroup;
  createdAt?: string;
}

/** Пара токенов без профиля (ответ `/auth/refresh`, S-04). */
export interface AuthTokens {
  accessToken: string;
  tokenType: string;
}

/** Ответ успешной аутентификации (access — Bearer, refresh — HttpOnly-cookie). */
export interface AuthSession extends AuthTokens {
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

/** Конверт пагинации SPEC § 1. */
export interface Paginated<T> {
  items: T[];
  total: number;
  limit: number;
  offset: number;
}
