import { beforeEach, describe, expect, it } from "vitest";
import { createApi, type Api } from "./endpoints";
import { createMockTransport } from "./mock/transport";

const LESSON_ID = "math-g1-u1-l01";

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

beforeEach(() => {
  sessionStorage.clear();
});

describe("классы и каталог (S-09, реальные формы)", () => {
  it("нормализует класс из ownerTeacherId и списка items", async () => {
    const api = makeApi();
    await loginTeacher(api);

    const classes = await api.listClasses();
    expect(classes[0]).toMatchObject({
      id: "c-1a",
      name: "1 «А»",
      grade: 1,
      schoolYear: "2026/2027",
      teacherId: "u-teacher",
      inviteCode: "MAT-1A",
      memberCount: 2,
    });

    const created = await api.createClass({ name: "2 «В»", grade: 2 });
    expect(created).toMatchObject({
      name: "2 «В»",
      grade: 2,
      teacherId: "u-teacher",
      inviteCode: expect.stringMatching(/^CLS-/),
    });
  });

  it("отдаёт курс с юнитами и опубликованными уроками", async () => {
    const api = makeApi();
    await loginTeacher(api);
    const courses = await api.listCourses();
    expect(courses).toHaveLength(30);
    expect(courses[0]).toMatchObject({
      id: "course-math-1",
      level: "base",
      title: "Математика, 1 класс",
    });

    const course = await api.getCourse(courses[0].id);
    expect(course.level).toBe("base");
    expect(course.units[0].lessons[0]).toMatchObject({
      slug: LESSON_ID,
      title: expect.stringContaining("Счёт"),
    });

    const base = await api.listCourses("base");
    expect(base).toHaveLength(29);
    expect(base.every((item) => item.level === "base")).toBe(true);

    const advanced = await api.listCourses("advanced");
    expect(advanced).toHaveLength(1);
    expect(advanced[0]).toMatchObject({
      id: "course-math-7-advanced",
      level: "advanced",
      grade: 7,
      title: "Математика, 7 класс (углублённый)",
    });
    const advancedDetail = await api.getCourse(advanced[0].id);
    expect(advancedDetail.level).toBe("advanced");
    expect(advancedDetail.units[0].lessons).toHaveLength(5);
  });
});

describe("назначения, дашборд и прогресс", () => {
  it("ученик видит назначение класса, учитель создаёт новое", async () => {
    const api = makeApi();
    await loginStudent(api);
    const mine = await api.listMyAssignments();
    expect(mine).toHaveLength(3);
    expect(mine[0]).toMatchObject({
      classId: "c-1a",
      lessonSlug: LESSON_ID,
      kind: "homework",
      status: "pending",
    });

    await loginTeacher(api);
    const assignments = await api.listClassAssignments("c-1a");
    expect(assignments[0].status).toBe("active");

    const created = await api.createAssignment({
      classId: "c-1a",
      lessonId: LESSON_ID,
      kind: "classwork",
      dueAt: "2026-12-20T10:00:00Z",
    });
    expect(created).toMatchObject({ kind: "classwork", completedCount: 0, memberCount: 2 });
    expect(await api.listClassAssignments("c-1a")).toHaveLength(4);

    await loginStudent(api);
    const updated = await api.listMyAssignments();
    expect(updated.map((item) => item.kind)).toEqual([
      "homework",
      "classwork",
      "homework",
      "classwork",
    ]);
  });

  it("дашборд класса и прогресс ученика считаются по попыткам", async () => {
    const api = makeApi();
    await loginStudent(api);
    const attempt = await api.startAttempt({ lessonId: LESSON_ID });
    await api.submitAnswers(attempt.id, [
      { exerciseId: "ex-01", type: "single_choice", selectedIndex: 2, hintsUsed: 0 },
    ]);
    await api.finishAttempt(attempt.id);

    const progress = await api.getMyProgress();
    expect(progress.total).toBe(3);
    const math = progress.items.find((item) => item.lessonSlug === LESSON_ID);
    expect(math?.mastery).toBe(1);
    expect(progress.averageMastery).toBeCloseTo((1 + 0.4 + 0.9) / 3, 4);

    await loginTeacher(api);
    const dashboard = await api.getClassDashboard("c-1a");
    expect(dashboard).toMatchObject({
      classId: "c-1a",
      memberCount: 2,
      consentsGranted: 2,
      assignmentsCount: 3,
    });
    const masha = dashboard.students.find((student) => student.studentId === "u-masha");
    expect(masha?.attemptsCount).toBe(1);
    expect(masha?.masteryAvg).toBe(1);
  });
});

describe("загрузка работы и ревью учителя", () => {
  it("ученик загружает manual_review, учитель принимает работу", async () => {
    const api = makeApi();
    await loginStudent(api);
    const attempt = await api.startAttempt({
      lessonId: LESSON_ID,
      assignmentId: "asg-demo-1",
    });

    const file = new File(["png-bytes"], "work.png", { type: "image/png" });
    const submission = await api.uploadSubmission({
      file,
      attemptId: attempt.id,
      exerciseId: "hw-04",
    });
    expect(submission).toMatchObject({
      originalName: "work.png",
      mime: "image/png",
      status: "uploaded",
      verdict: null,
      attemptId: attempt.id,
      exerciseId: "hw-04",
    });

    await api.submitAnswers(attempt.id, [
      { exerciseId: "hw-04", type: "manual_review", hintsUsed: 0 },
    ]);
    const finished = await api.finishAttempt(attempt.id);
    expect(finished.answers[0]).toMatchObject({ verdict: "manual_review", score: 0, maxScore: 3 });

    await loginTeacher(api);
    const queue = await api.listSubmissions("uploaded");
    expect(queue.items).toHaveLength(1);
    expect(queue.items[0].studentName).toBe("Маша");

    const reviewed = await api.reviewSubmission(submission.id, {
      verdict: "accepted",
      comment: "Аккуратно!",
    });
    expect(reviewed).toMatchObject({
      status: "reviewed",
      verdict: "accepted",
      teacherComment: "Аккуратно!",
    });
    expect((await api.listSubmissions("uploaded")).items).toHaveLength(0);

    // Повторное ревью разрешено (S-06): отклонение обнуляет балл.
    const rejected = await api.reviewSubmission(submission.id, { verdict: "rejected" });
    expect(rejected.status).toBe("rejected");

    await loginStudent(api);
    const result = await api.getAttempt(attempt.id);
    expect(result.answers[0].verdict).toBe("incorrect");
    expect(result.answers[0].score).toBe(0);
  });

  it("ошибки загрузки приходят в конверте с кодом", async () => {
    const api = makeApi();
    await loginStudent(api);
    await expect(
      api.uploadSubmission({
        file: new File(["text"], "note.txt", { type: "text/plain" }),
      }),
    ).rejects.toMatchObject({ status: 422, code: "invalid_file_type" });
  });
});

describe("админка S-19a/S-19b (моки)", () => {
  async function loginAdmin(api: Api): Promise<void> {
    await api.login({ email: "admin@ruschool.dev", password: "admin123" });
  }

  it("ищет пользователей, защищает себя и пишет аудит", async () => {
    const api = makeApi();
    await loginAdmin(api);

    const found = await api.listAdminUsers({ q: "маша", role: "student" });
    expect(found.total).toBe(1);
    expect(found.items[0]).toMatchObject({
      id: "u-masha",
      role: "student",
      isActive: true,
    });

    const updated = await api.updateAdminUser("u-petya", { isActive: true, role: "student" });
    expect(updated.isActive).toBe(true);

    await expect(api.updateAdminUser("u-admin", { isActive: false })).rejects.toMatchObject({
      status: 403,
      code: "self_protection",
    });

    const audit = await api.listAdminAudit({ action: "admin.user.updated", actorId: "u-admin" });
    expect(audit.items.length).toBeGreaterThanOrEqual(2);
    expect(audit.items[0]).toMatchObject({
      action: "admin.user.updated",
      target: "u-petya",
    });
    expect(JSON.stringify(audit.items)).not.toContain("admin123");
  });

  it("маскирует ключ, не трогает его без apiKey и делает soft delete", async () => {
    const api = makeApi();
    await loginAdmin(api);

    const before = await api.listAdminProviders();
    const openai = before.items.find((item) => item.id === "p-openai");
    expect(openai?.apiKeyMasked).toBe("sk-***1234");
    expect(JSON.stringify(before)).not.toContain("sk-demo-openai-1234");

    const renamed = await api.updateAdminProvider("p-openai", { name: "OpenAI mini" });
    expect(renamed.name).toBe("OpenAI mini");
    expect(renamed.apiKeyMasked).toBe("sk-***1234");

    await expect(
      api.updateAdminProvider("p-openai", { apiKey: "" }),
    ).rejects.toMatchObject({ status: 422 });

    const rotated = await api.updateAdminProvider("p-openai", { apiKey: "sk-new-secret-9876" });
    expect(rotated.apiKeyMasked).toBe("sk-***9876");
    const rotatedAudit = await api.listAdminAudit({
      action: "admin.provider.key_rotated",
    });
    expect(rotatedAudit.items[0].target).toBe("p-openai");
    expect(JSON.stringify(rotatedAudit.items)).not.toContain("sk-new-secret-9876");

    const created = await api.createAdminProvider({
      kind: "lmstudio",
      name: "LM Studio",
      baseUrl: "http://localhost:1234/v1",
      model: "local-model",
      apiKey: "sk-create-secret-1111",
      extra: { folderId: "demo" },
    });
    expect(created.apiKeyMasked).toBe("sk-***1111");

    const deleted = await api.deleteAdminProvider(created.id);
    expect(deleted.enabled).toBe(false);
  });

  it("отдаёт квоты и фильтрует аудит с пагинацией", async () => {
    const api = makeApi();
    await loginAdmin(api);

    const quotas = await api.listAdminQuotas();
    const openai = quotas.items.find((item) => item.providerId === "p-openai");
    expect(openai).toMatchObject({
      tokensTotal: 165_000,
      calls: 320,
      budgetLimitRub: 1000,
      overBudget: false,
    });
    const yandex = quotas.items.find((item) => item.providerId === "p-yandex");
    expect(yandex?.overBudget).toBe(true);
    expect(yandex?.tokensRemaining).toBe(0);
    expect(quotas.periodStart).toMatch(/^\d{4}-\d{2}-01T/);

    const page = await api.listAdminAudit({ limit: 2, offset: 0 });
    expect(page.items).toHaveLength(2);
    expect(page.total).toBeGreaterThan(2);

    const filtered = await api.listAdminAudit({ action: "admin.provider.created" });
    expect(filtered.items).toHaveLength(1);
    expect(filtered.items[0].action).toBe("admin.provider.created");
  });
});
