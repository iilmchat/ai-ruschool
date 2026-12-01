import { ApiError, NETWORK_ERROR_CODE } from "./errors";

export type HttpMethod = "GET" | "POST" | "PATCH" | "DELETE";

/** Низкоуровневый HTTP-запрос; транспорт может быть реальным fetch или моком. */
export interface HttpRequest {
  method: HttpMethod;
  url: string;
  headers: Record<string, string>;
  body: string | null;
  credentials: "include";
}

export interface HttpResponse {
  status: number;
  /** Разобранный JSON-конверт или null (204/пустой ответ). */
  body: unknown;
}

export type Transport = (request: HttpRequest) => Promise<HttpResponse>;

/** Реальный транспорт: fetch с cookie (`credentials: include`) и JSON. */
export const fetchTransport: Transport = async (request) => {
  let response: Response;
  try {
    response = await fetch(request.url, {
      method: request.method,
      headers: request.headers,
      body: request.body,
      credentials: request.credentials,
    });
  } catch {
    throw new ApiError(0, NETWORK_ERROR_CODE, "Сеть недоступна: сервер не отвечает");
  }

  if (response.status === 204) {
    return { status: response.status, body: null };
  }

  const text = await response.text();
  let body: unknown = null;
  if (text.length > 0) {
    try {
      body = JSON.parse(text) as unknown;
    } catch {
      body = null;
    }
  }
  return { status: response.status, body };
};
