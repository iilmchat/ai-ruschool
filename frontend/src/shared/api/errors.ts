/** Единый формат ошибок API для всего приложения (SPEC § 1, RULES § 2.5). */

export const NETWORK_ERROR_CODE = "network_error";
export const INVALID_RESPONSE_CODE = "invalid_response";

export class ApiError extends Error {
  /** HTTP-статус; 0 — сеть недоступна, ответа нет. */
  readonly status: number;
  /** Машинный код для ветвления UI (`email_taken`, `invalid_credentials`, …). */
  readonly code: string;

  constructor(status: number, code: string, message: string) {
    super(message);
    this.name = "ApiError";
    this.status = status;
    this.code = code;
  }
}

export function isApiError(value: unknown): value is ApiError {
  return value instanceof ApiError;
}

/** Код по умолчанию, если сервер не прислал машинный код в `data.code`. */
export function codeForStatus(status: number): string {
  switch (status) {
    case 400:
      return "bad_request";
    case 401:
      return "unauthorized";
    case 403:
      return "forbidden";
    case 404:
      return "not_found";
    case 409:
      return "conflict";
    case 422:
      return "validation_error";
    case 429:
      return "rate_limited";
    default:
      return `http_${status}`;
  }
}

export function isApiEnvelope(value: unknown): value is {
  success: boolean;
  data: unknown;
  message: string | null;
} {
  if (typeof value !== "object" || value === null) {
    return false;
  }
  const candidate = value as Record<string, unknown>;
  return typeof candidate.success === "boolean" && "data" in candidate;
}
