import { describe, expect, it, vi } from "vitest";
import { HttpApiClient } from "./client";
import { ApiError } from "./errors";
import { createTokenStore } from "./tokenStore";
import type { HttpRequest, HttpResponse, Transport } from "./transport";

function envelopeOk<T>(data: T): unknown {
  return { success: true, data, message: null };
}

function envelopeError(code: string, message: string): unknown {
  return { success: false, data: { code }, message };
}

function scriptedTransport(handler: (request: HttpRequest, index: number) => HttpResponse) {
  const calls: HttpRequest[] = [];
  const transport: Transport = async (request) => {
    calls.push(request);
    return handler(request, calls.length - 1);
  };
  return { transport, calls };
}

function makeClient(transport: Transport, options: { onUnauthorized?: () => void } = {}) {
  const tokenStore = createTokenStore();
  const client = new HttpApiClient({
    baseUrl: "/api/v1",
    transport,
    tokenStore,
    onUnauthorized: options.onUnauthorized,
  });
  return { client, tokenStore };
}

describe("HttpApiClient", () => {
  it("возвращает data из конверта и отправляет Bearer", async () => {
    const { transport, calls } = scriptedTransport(() => ({
      status: 200,
      body: envelopeOk({ id: "u-1" }),
    }));
    const { client, tokenStore } = makeClient(transport);
    tokenStore.set("access-1");

    const data = await client.request<{ id: string }>("/me");

    expect(data).toEqual({ id: "u-1" });
    expect(calls[0].headers.Authorization).toBe("Bearer access-1");
    expect(calls[0].credentials).toBe("include");
  });

  it("собирает query и JSON-тело", async () => {
    const { transport, calls } = scriptedTransport(() => ({
      status: 200,
      body: envelopeOk(null),
    }));
    const { client } = makeClient(transport);

    await client.request("/classes", {
      method: "POST",
      query: { limit: 10, offset: undefined },
      body: { name: "1 «А»" },
    });

    expect(calls[0].url).toBe("/api/v1/classes?limit=10");
    expect(calls[0].body).toBe('{"name":"1 «А»"}');
    expect(calls[0].headers["Content-Type"]).toBe("application/json");
  });

  it("превращает ошибочный конверт в ApiError с кодом", async () => {
    const { transport } = scriptedTransport(() => ({
      status: 409,
      body: envelopeError("email_taken", "Этот email уже занят"),
    }));
    const { client } = makeClient(transport);

    await expect(client.request("/auth/register", { method: "POST" })).rejects.toMatchObject({
      name: "ApiError",
      status: 409,
      code: "email_taken",
      message: "Этот email уже занят",
    });
  });

  it("при 401 обновляет сессию и повторяет запрос", async () => {
    const { transport, calls } = scriptedTransport((request) => {
      if (request.url.endsWith("/auth/refresh")) {
        return {
          status: 200,
          body: envelopeOk({
            accessToken: "access-new",
            tokenType: "bearer",
            user: { id: "u-1", role: "teacher" },
          }),
        };
      }
      return request.headers.Authorization === "Bearer access-new"
        ? { status: 200, body: envelopeOk({ id: "u-1" }) }
        : { status: 401, body: envelopeError("unauthorized", "Нужно войти") };
    });
    const { client, tokenStore } = makeClient(transport);
    tokenStore.set("access-old");

    const data = await client.request<{ id: string }>("/me");

    expect(data).toEqual({ id: "u-1" });
    expect(calls).toHaveLength(3);
    expect(calls[2].headers.Authorization).toBe("Bearer access-new");
  });

  it("дедуплицирует параллельные refresh", async () => {
    let refreshCalls = 0;
    const { transport } = scriptedTransport((request) => {
      if (request.url.endsWith("/auth/refresh")) {
        refreshCalls += 1;
        return {
          status: 200,
          body: envelopeOk({
            accessToken: "access-new",
            tokenType: "bearer",
            user: { id: "u-1", role: "teacher" },
          }),
        };
      }
      return request.headers.Authorization === "Bearer access-new"
        ? { status: 200, body: envelopeOk({ ok: true }) }
        : { status: 401, body: envelopeError("unauthorized", "Нужно войти") };
    });
    const { client, tokenStore } = makeClient(transport);
    tokenStore.set("access-old");

    const [first, second] = await Promise.all([
      client.request<{ ok: boolean }>("/me"),
      client.request<{ ok: boolean }>("/me"),
    ]);

    expect(first.ok).toBe(true);
    expect(second.ok).toBe(true);
    expect(refreshCalls).toBe(1);
  });

  it("при неудачном refresh очищает сессию и сообщает приложению", async () => {
    const onUnauthorized = vi.fn();
    const { transport } = scriptedTransport(() => ({
      status: 401,
      body: envelopeError("unauthorized", "Нужно войти"),
    }));
    const { client, tokenStore } = makeClient(transport, { onUnauthorized });
    tokenStore.set("access-old");

    await expect(client.request("/me")).rejects.toMatchObject({ status: 401 });
    expect(onUnauthorized).toHaveBeenCalledTimes(1);
    expect(tokenStore.get()).toBeNull();
  });

  it("сетевой сбой приводит к ApiError network_error", async () => {
    const { transport } = scriptedTransport(() => {
      throw new Error("offline");
    });
    const { client } = makeClient(transport);

    await expect(client.request("/me")).rejects.toBeInstanceOf(ApiError);
    await expect(client.request("/me")).rejects.toMatchObject({
      status: 0,
      code: "network_error",
    });
  });

  it("204 возвращает undefined", async () => {
    const { transport } = scriptedTransport(() => ({ status: 204, body: null }));
    const { client } = makeClient(transport);
    await expect(client.request("/auth/logout", { method: "POST" })).resolves.toBeUndefined();
  });

  it("неожиданный успешный ответ — invalid_response", async () => {
    const { transport } = scriptedTransport(() => ({ status: 200, body: { hello: "world" } }));
    const { client } = makeClient(transport);
    await expect(client.request("/me")).rejects.toMatchObject({ code: "invalid_response" });
  });
});
