/** Транспорт API: fetch в проде и in-memory моки в тестах/демо. */

export type HttpMethod = "GET" | "POST" | "PUT" | "PATCH" | "DELETE";

export interface HttpRequest {
  method: HttpMethod;
  url: string;
  headers: Record<string, string>;
  /** JSON-строка, multipart FormData или отсутствие тела. */
  body: string | FormData | null;
  credentials: "include" | "same-origin" | "omit";
}

export interface HttpResponse {
  status: number;
  body: unknown;
}

export type Transport = (request: HttpRequest) => Promise<HttpResponse>;

/** Реальный транспорт через fetch; ошибки сети пробрасываются в клиент. */
export const fetchTransport: Transport = async (request) => {
  const response = await fetch(request.url, {
    method: request.method,
    headers: request.headers,
    body: request.body,
    credentials: request.credentials,
  });

  let body: unknown = null;
  if (response.status !== 204) {
    const text = await response.text();
    if (text.length > 0) {
      try {
        body = JSON.parse(text) as unknown;
      } catch {
        body = text;
      }
    }
  }

  return { status: response.status, body };
};
