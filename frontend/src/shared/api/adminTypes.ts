import type { Role } from "./types";

/** DTO админки S-19a: пользователи, классы, LLM-провайдеры, квоты, аудит. */

export type ProviderKind = "openai" | "ollama" | "lmstudio" | "yandexgpt" | "gigachat";

export interface AdminUser {
  id: string;
  role: Role;
  displayName: string;
  email: string | null;
  login: string | null;
  isActive: boolean;
  createdAt: string;
}

export interface AdminUserList {
  items: AdminUser[];
  total: number;
  limit: number;
  offset: number;
}

export interface UpdateAdminUserPayload {
  role?: Role;
  isActive?: boolean;
}

export interface AdminClass {
  id: string;
  name: string;
  grade: number;
  ownerTeacherId: string;
  memberCount: number;
}

export interface AdminClassList {
  items: AdminClass[];
  total: number;
}

export interface LlmProvider {
  id: string;
  kind: ProviderKind;
  name: string;
  baseUrl: string;
  model: string;
  /** Только маска `sk-***last4`; полный ключ API не возвращает. */
  apiKeyMasked: string;
  enabled: boolean;
  priority: number;
  monthlyBudgetRub: number;
  monthlyTokenLimit: number;
  extra: Record<string, unknown>;
  createdAt: string;
  updatedAt: string;
}

export interface LlmProviderList {
  items: LlmProvider[];
  total: number;
}

/** Поля формы провайдера; `apiKey` пишется только при создании/ротации. */
export interface ProviderPayload {
  kind: ProviderKind;
  name: string;
  baseUrl: string;
  model: string;
  apiKey?: string;
  enabled?: boolean;
  priority?: number;
  monthlyBudgetRub?: number;
  monthlyTokenLimit?: number;
  extra?: Record<string, unknown>;
}

export interface ProviderQuota {
  providerId: string;
  providerName: string;
  tokensIn: number;
  tokensOut: number;
  tokensTotal: number;
  costRub: number;
  calls: number;
  budgetLimitRub: number;
  budgetRemainingRub: number;
  tokenLimit: number;
  tokensRemaining: number;
  overBudget: boolean;
}

export interface QuotaList {
  items: ProviderQuota[];
  total: number;
  periodStart: string;
}

export interface UpdateQuotaPayload {
  monthlyBudgetRub?: number;
  monthlyTokenLimit?: number;
}

export type AdminAuditAction =
  | "admin.user.updated"
  | "admin.provider.created"
  | "admin.provider.updated"
  | "admin.provider.key_rotated"
  | "admin.quota.updated";

export interface AdminAuditEntry {
  id: string;
  actorId: string;
  action: string;
  target: string;
  at: string;
  meta: Record<string, unknown>;
}

export interface AdminAuditList {
  items: AdminAuditEntry[];
  total: number;
  limit: number;
  offset: number;
}
