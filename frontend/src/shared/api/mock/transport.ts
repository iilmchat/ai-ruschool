import type { Transport } from "../transport";
import { createMockStore, handleMockRequest } from "./handlers";

export interface MockTransportOptions {
  /** База API для отсечения префикса (по умолчанию `/api/v1`). */
  baseUrl?: string;
  /** Задержка ответа, мс; в тестах 0. */
  latencyMs?: number;
}

function readBearer(headers: Record<string, string>): string | null {
  const value = headers.Authorization ?? headers.authorization;
  if (!value) {
    return null;
  }
  const match = /^Bearer\s+(.+)$/i.exec(value);
  return match ? match[1] : null;
}

function delay(ms: number): Promise<void> {
  return new Promise((resolve) => {
    setTimeout(resolve, ms);
  });
}

/**
 * Транспорт мок-API: тот же контракт, что у fetch, но без сети.
 * Состояние живёт в памяти вкладки; refresh-«cookie» — в sessionStorage.
 */
export function createMockTransport(options: MockTransportOptions = {}): Transport {
  const store = createMockStore();
  const basePath = new URL(options.baseUrl ?? "/api/v1", "http://mock.local")
    .pathname.replace(/\/+$/, "");
  const latencyMs =
    options.latencyMs ?? (import.meta.env.MODE === "test" ? 0 : 200);

  return async (request) => {
    if (latencyMs > 0) {
      await delay(latencyMs);
    }

    const url = new URL(request.url, "http://mock.local");
    let path = url.pathname;
    if (basePath && path.startsWith(basePath)) {
      path = path.slice(basePath.length);
    }
    if (!path.startsWith("/")) {
      path = `/${path}`;
    }

    let body: unknown = null;
    if (typeof FormData !== "undefined" && request.body instanceof FormData) {
      const form: Record<string, unknown> = {};
      request.body.forEach((value, key) => {
        form[key] = value;
      });
      body = form;
    } else if (request.body !== null) {
      try {
        body = JSON.parse(request.body as string) as unknown;
      } catch {
        return {
          status: 400,
          body: { success: false, data: { code: "bad_json" }, message: "Некорректный JSON" },
        };
      }
    }

    const result = handleMockRequest(store, {
      method: request.method,
      path,
      query: url.searchParams,
      body,
      accessToken: readBearer(request.headers),
    });

    return { status: result.status, body: result.envelope };
  };
}
