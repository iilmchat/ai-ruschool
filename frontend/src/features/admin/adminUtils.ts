import type { ProviderKind, Role } from "../../shared/api";
import type { TranslationKey } from "../../shared/i18n";

export const PROVIDER_KINDS: ProviderKind[] = [
  "openai",
  "ollama",
  "lmstudio",
  "yandexgpt",
  "gigachat",
];

export const PROVIDER_KIND_KEYS: Record<ProviderKind, TranslationKey> = {
  openai: "admin.kind.openai",
  ollama: "admin.kind.ollama",
  lmstudio: "admin.kind.lmstudio",
  yandexgpt: "admin.kind.yandexgpt",
  gigachat: "admin.kind.gigachat",
};

export const ADMIN_ROLES: Role[] = ["student", "teacher", "parent", "admin"];

/** Точные имена событий аудита S-19a (фильтр без префиксов). */
export const AUDIT_ACTIONS = [
  "admin.user.updated",
  "admin.provider.created",
  "admin.provider.updated",
  "admin.provider.key_rotated",
  "admin.quota.updated",
] as const;

/** Процент использования лимита; null — лимит не задан. */
export function quotaPercent(used: number, limit: number): number | null {
  if (!Number.isFinite(limit) || limit <= 0) {
    return null;
  }
  return Math.min(100, Math.round((used / limit) * 100));
}

/** Предупреждение FinOps — строго больше 80 %. */
export function isQuotaWarning(percent: number | null): boolean {
  return percent !== null && percent > 80;
}

export function formatNumber(value: number): string {
  return new Intl.NumberFormat("ru-RU").format(value);
}

export type ParsedExtra =
  | { ok: true; value: Record<string, unknown> }
  | { ok: false };

/** JSON-редактор extra: только объект, массивы и примитивы не принимаются. */
export function parseExtraJson(text: string): ParsedExtra {
  if (text.trim() === "") {
    return { ok: true, value: {} };
  }
  try {
    const parsed: unknown = JSON.parse(text);
    if (typeof parsed !== "object" || parsed === null || Array.isArray(parsed)) {
      return { ok: false };
    }
    return { ok: true, value: parsed as Record<string, unknown> };
  } catch {
    return { ok: false };
  }
}

export function extraToJson(extra: Record<string, unknown>): string {
  return Object.keys(extra).length > 0 ? JSON.stringify(extra, null, 2) : "{}";
}

/** Безопасное отображение meta аудита: ключи вроде apiKey не раскрываем. */
export function safeAuditMeta(meta: Record<string, unknown>): Record<string, unknown> {
  return Object.fromEntries(
    Object.entries(meta).filter(
      ([key]) => !/api[-_]?key|secret|password|^token$/i.test(key),
    ),
  );
}
