import {
  ApiError,
  INVALID_RESPONSE_CODE,
  NETWORK_ERROR_CODE,
  codeForStatus,
  isApiEnvelope,
} from "./errors";
import { createTokenStore, type AccessTokenStore } from "./tokenStore";
import type { HttpMethod, HttpRequest, HttpResponse, Transport } from "./transport";
import type { AuthTokens } from "./types";

export interface RequestOptions {
  method?: HttpMethod;
  /** Тело запроса; сериализуется в JSON. */
  body?: unknown;
  /** Multipart-тело (загрузка файла); имеет приоритет над `body`. */
  form?: FormData;
  /** Query-параметры (undefined-значения отбрасываются). */
  query?: Record<string, string | number | undefined>;
  /**
   * Автоматический refresh при 401. Для `/auth/login`, `/auth/register`,
   * `/auth/refresh` выключается — иначе получим рекурсию.
   */
  refresh?: boolean;
}

export interface ApiClientOptions {
  baseUrl: string;
  transport: Transport;
  tokenStore?: AccessTokenStore;
  /** Вызывается, когда сессию восстановить не удалось (нужен повторный вход). */
  onUnauthorized?: () => void;
}

export interface ApiClient {
  request<T>(path: string, options?: RequestOptions): Promise<T>;
  /** Ротация refresh-cookie → новый access-токен. */
  refreshSession(): Promise<AuthTokens>;
  getAccessToken(): string | null;
  setAccessToken(token: string | null): void;
}

/**
 * Typed fetch-обёртка под конверт SPEC § 1:
 * - добавляет Bearer;
 * - при 401 один раз пробует `/auth/refresh` (HttpOnly-cookie) и повторяет запрос;
 * - приводит любые сбои к `ApiError` с HTTP-статусом и машинным кодом.
 */
export class HttpApiClient implements ApiClient {
  private readonly baseUrl: string;
  private readonly transport: Transport;
  private readonly tokenStore: AccessTokenStore;
  private readonly onUnauthorized?: () => void;
  private refreshPromise: Promise<AuthTokens> | null = null;

  constructor(options: ApiClientOptions) {
    this.baseUrl = options.baseUrl.replace(/\/+$/, "");
    this.transport = options.transport;
    this.tokenStore = options.tokenStore ?? createTokenStore();
    this.onUnauthorized = options.onUnauthorized;
  }

  getAccessToken(): string | null {
    return this.tokenStore.get();
  }

  setAccessToken(token: string | null): void {
    this.tokenStore.set(token);
  }

  async request<T>(path: string, options: RequestOptions = {}): Promise<T> {
    let response = await this.send(path, options);

    if (response.status === 401 && options.refresh !== false) {
      try {
        await this.refreshSession();
      } catch {
        this.tokenStore.set(null);
        this.onUnauthorized?.();
        // Отдаём исходную 401-ошибку сервера, а не ошибку refresh.
        return this.parse<T>(response);
      }
      response = await this.send(path, options);
      if (response.status === 401) {
        this.tokenStore.set(null);
        this.onUnauthorized?.();
      }
    }

    return this.parse<T>(response);
  }

  refreshSession(): Promise<AuthTokens> {
    if (!this.refreshPromise) {
      this.refreshPromise = this.request<AuthTokens>("/auth/refresh", {
        method: "POST",
        refresh: false,
      })
        .then((session) => {
          this.tokenStore.set(session.accessToken);
          return session;
        })
        .catch((error: unknown) => {
          this.tokenStore.set(null);
          throw error;
        })
        .finally(() => {
          this.refreshPromise = null;
        });
    }
    return this.refreshPromise;
  }

  private async send(path: string, options: RequestOptions): Promise<HttpResponse> {
    const request = this.buildRequest(path, options);
    try {
      return await this.transport(request);
    } catch (error) {
      throw asApiError(error);
    }
  }

  private buildRequest(path: string, options: RequestOptions): HttpRequest {
    const method = options.method ?? "GET";
    const headers: Record<string, string> = { Accept: "application/json" };
    const token = this.tokenStore.get();
    if (token) {
      headers.Authorization = `Bearer ${token}`;
    }

    let body: string | FormData | null = null;
    if (options.form !== undefined) {
      // Content-Type с boundary выставляет браузер; вручную не задаём.
      body = options.form;
    } else if (options.body !== undefined) {
      headers["Content-Type"] = "application/json";
      body = JSON.stringify(options.body);
    }

    const query = new URLSearchParams();
    for (const [key, value] of Object.entries(options.query ?? {})) {
      if (value !== undefined) {
        query.set(key, String(value));
      }
    }
    const suffix = query.toString() ? `?${query.toString()}` : "";

    return {
      method,
      url: `${this.baseUrl}${path}${suffix}`,
      headers,
      body,
      credentials: "include",
    };
  }

  private parse<T>(response: HttpResponse): T {
    if (response.status === 204) {
      return undefined as T;
    }

    const ok = response.status >= 200 && response.status < 300;
    if (!isApiEnvelope(response.body)) {
      throw new ApiError(
        response.status,
        ok ? INVALID_RESPONSE_CODE : codeForStatus(response.status),
        ok ? "Сервер вернул неожиданный ответ" : "Ошибка сервера",
      );
    }

    if (!ok || !response.body.success) {
      const data = response.body.data;
      const code =
        typeof data === "object" &&
        data !== null &&
        typeof (data as { code?: unknown }).code === "string"
          ? (data as { code: string }).code
          : codeForStatus(response.status);
      throw new ApiError(response.status, code, response.body.message ?? "Ошибка запроса");
    }

    return response.body.data as T;
  }
}

function asApiError(error: unknown): ApiError {
  if (error instanceof ApiError) {
    return error;
  }
  return new ApiError(0, NETWORK_ERROR_CODE, "Сеть недоступна: сервер не отвечает");
}
