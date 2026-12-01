import { beforeEach, describe, expect, it } from "vitest";
import { createApi, type Api } from "./endpoints";
import { MOCK_REFRESH_STORAGE_KEY } from "./mock/handlers";
import { createMockTransport } from "./mock/transport";
import type { HttpRequest, Transport } from "./transport";

function makeApi(): Api {
  return createApi({
    baseUrl: "/api/v1",
    transport: createMockTransport({ latencyMs: 0 }),
  });
}

beforeEach(() => {
  sessionStorage.clear();
});

describe("мок-API по контрактам SPEC § 2", () => {
  it("учитель входит по email, видит классы и создаёт новый", async () => {
    const api = makeApi();
    const session = await api.login({ email: "teacher@ruschool.dev", password: "teacher123" });

    expect(session.user.role).toBe("teacher");
    expect(session.user.displayName).toBe("Анна Петровна");
    expect(await api.me()).toMatchObject({ id: "u-teacher", email: "teacher@ruschool.dev" });

    const classes = await api.listClasses();
    expect(classes.map((cls) => cls.inviteCode)).toContain("MAT-1A");

    const created = await api.createClass({ name: "2 «В»", grade: 2 });
    expect(created.grade).toBe(2);
    expect(created.inviteCode).toMatch(/^CLS-[A-Z2-9]{6}$/);
    expect((await api.listClasses()).some((cls) => cls.id === created.id)).toBe(true);
  });

  it("ученик входит по инвайт-коду и логину без email", async () => {
    const api = makeApi();
    const session = await api.loginStudent({
      inviteCode: "mat-1a",
      login: "masha",
      password: "masha123",
    });

    expect(session.user).toMatchObject({
      id: "u-masha",
      role: "student",
      displayName: "Маша",
      email: null,
      ageGroup: "child",
    });
    expect(await api.me()).toMatchObject({ role: "student" });
    expect((await api.listClasses()).map((cls) => cls.inviteCode)).toEqual(["MAT-1A"]);
  });

  it("неверный код класса или пароль дают 401", async () => {
    const api = makeApi();
    await expect(
      api.loginStudent({ inviteCode: "WRONG", login: "masha", password: "masha123" }),
    ).rejects.toMatchObject({ status: 401, code: "invalid_credentials" });
    await expect(
      api.loginStudent({ inviteCode: "MAT-1A", login: "masha", password: "wrong" }),
    ).rejects.toMatchObject({ status: 401 });
  });

  it("регистрация родителя, дубль email — 409", async () => {
    const api = makeApi();
    const session = await api.register({
      role: "parent",
      email: "new.parent@ruschool.dev",
      password: "parent123",
      displayName: "Ирина Сергеевна",
    });
    expect(session.user).toMatchObject({ role: "parent", email: "new.parent@ruschool.dev" });

    await expect(
      api.register({
        role: "teacher",
        email: "NEW.PARENT@ruschool.dev",
        password: "parent123",
        displayName: "Другой человек",
      }),
    ).rejects.toMatchObject({ status: 409, code: "email_taken" });
  });

  it("refresh продлевает сессию, logout отзывает доступ", async () => {
    const api = makeApi();
    await api.login({ email: "parent@ruschool.dev", password: "parent123" });

    const refreshed = await api.refresh();
    expect(refreshed.accessToken).not.toHaveLength(0);
    expect(await api.me()).toMatchObject({ role: "parent" });

    await api.logout();
    await expect(api.me()).rejects.toMatchObject({ status: 401 });
    await expect(api.refresh()).rejects.toMatchObject({ status: 401, code: "refresh_invalid" });
  });

  it("ученик присоединяется к классу по коду, учителю это запрещено", async () => {
    const student = makeApi();
    await student.loginStudent({ inviteCode: "MAT-1A", login: "masha", password: "masha123" });
    const joined = await student.joinClass({ inviteCode: "MAT-1B" });
    expect(joined.inviteCode).toBe("MAT-1B");
    expect(joined.memberCount).toBe(1);
    expect((await student.listClasses())).toHaveLength(2);
    await expect(student.joinClass({ inviteCode: "NOPE" })).rejects.toMatchObject({
      status: 404,
      code: "class_not_found",
    });

    const teacher = makeApi();
    await teacher.login({ email: "teacher@ruschool.dev", password: "teacher123" });
    await expect(teacher.joinClass({ inviteCode: "MAT-1A" })).rejects.toMatchObject({
      status: 403,
    });
  });

  it("ответы мока соблюдают конверт {success,data,message}", async () => {
    const transport: Transport = createMockTransport({ latencyMs: 0 });

    const success = await transport({
      method: "POST",
      url: "/api/v1/auth/login",
      headers: {},
      body: JSON.stringify({ email: "teacher@ruschool.dev", password: "teacher123" }),
      credentials: "include",
    });
    expect(success.status).toBe(200);
    expect(success.body).toMatchObject({
      success: true,
      message: null,
      data: { tokenType: "bearer" },
    });

    const request: HttpRequest = {
      method: "GET",
      url: "/api/v1/me",
      headers: {},
      body: null,
      credentials: "include",
    };
    const failure = await transport(request);
    expect(failure.status).toBe(401);
    expect(failure.body).toMatchObject({
      success: false,
      data: { code: "unauthorized" },
    });
  });

  it("мок хранит refresh-«cookie» отдельно от access-токена", async () => {
    const api = makeApi();
    await api.login({ email: "teacher@ruschool.dev", password: "teacher123" });
    expect(sessionStorage.getItem(MOCK_REFRESH_STORAGE_KEY)).toContain("mock-refresh-");
    expect(api.getAccessToken()).toContain("mock-access-");
  });
});
