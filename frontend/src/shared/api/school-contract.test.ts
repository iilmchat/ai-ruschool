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
    expect(courses).toHaveLength(1);

    const course = await api.getCourse(courses[0].id);
    expect(course.units[0].lessons[0]).toMatchObject({
      slug: LESSON_ID,
      title: expect.stringContaining("Счёт"),
    });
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
