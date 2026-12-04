import { beforeEach, describe, expect, it } from "vitest";
import { createApi, type Api } from "./endpoints";
import { createMockTransport } from "./mock/transport";

function makeApi(): Api {
  return createApi({
    baseUrl: "/api/v1",
    transport: createMockTransport({ latencyMs: 0 }),
  });
}

async function loginStudent(api: Api): Promise<void> {
  await api.loginStudent({ inviteCode: "MAT-1A", login: "masha", password: "masha123" });
}

async function loginTeacher(api: Api): Promise<void> {
  await api.login({ email: "teacher@ruschool.dev", password: "teacher123" });
}

async function upload(api: Api, name = "work.png") {
  return api.uploadSubmission({
    file: new File(["image"], name, { type: "image/png" }),
  });
}

beforeEach(() => {
  sessionStorage.clear();
});

describe("мок /ai/review-assist (S-21a/S-21b)", () => {
  it("возвращает анализ/флаги, не меняет вердикт и требует force после ревью", async () => {
    const api = makeApi();
    await loginStudent(api);
    const submission = await upload(api);

    await loginTeacher(api);
    const result = await api.reviewAssist({ submissionId: submission.id });
    expect(result).toMatchObject({
      confidence: 0.62,
      provider: "mock-local",
    });
    expect(result.analysis).toContain("Работа");
    expect(result.flags.map((flag) => flag.code)).toEqual([
      "low_effort",
      "plagiarism_suspected",
      "ai_assistance_suspected",
      "profile_mismatch",
    ]);

    // AI не меняет статус: работа всё ещё ждёт ручного ревью.
    const queue = await api.listSubmissions("uploaded");
    expect(queue.items.some((item) => item.id === submission.id)).toBe(true);

    await api.reviewSubmission(submission.id, { verdict: "accepted", comment: null });
    await expect(api.reviewAssist({ submissionId: submission.id })).rejects.toMatchObject({
      status: 409,
      code: "submission_not_ready",
    });
    await expect(
      api.reviewAssist({ submissionId: submission.id, force: true }),
    ).resolves.toMatchObject({ provider: "mock-local" });
  });

  it("даёт 503 и 429 по mock-сценарию", async () => {
    const api = makeApi();
    await loginStudent(api);
    const unavailable = await upload(api, "ai-503.png");
    const limited = await upload(api, "ai-429.png");

    await loginTeacher(api);
    await expect(
      api.reviewAssist({ submissionId: unavailable.id }),
    ).rejects.toMatchObject({ status: 503, code: "ai_unavailable" });
    await expect(api.reviewAssist({ submissionId: limited.id })).rejects.toMatchObject({
      status: 429,
      code: "rate_limited",
    });
  });

  it("закрыт для ученика", async () => {
    const api = makeApi();
    await loginStudent(api);
    const submission = await upload(api);
    await expect(
      api.reviewAssist({ submissionId: submission.id }),
    ).rejects.toMatchObject({ status: 403, code: "forbidden" });
  });
});
