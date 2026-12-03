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

async function studentApi(): Promise<Api> {
  const api = makeApi();
  await api.loginStudent({ inviteCode: "MAT-1A", login: "masha", password: "masha123" });
  return api;
}

beforeEach(() => {
  sessionStorage.clear();
});

describe("мок урока и попыток (SPEC § 2–3)", () => {
  it("отдаёт фикстуру lesson-01 без правильных ответов и разбора", async () => {
    const api = await studentApi();
    const lesson = await api.getLesson(LESSON_ID);

    expect(lesson.id).toBe(LESSON_ID);
    expect(lesson.title).toContain("Счёт от 1 до 10");
    expect(lesson.blocks.map((block) => block.type)).toEqual([
      "theory",
      "example",
      "note",
      "note",
      "figure",
      "figure",
      "figure",
      "figure",
      "figure",
      "figure",
    ]);
    expect(lesson.blocks.filter((block) => block.type === "figure")).toHaveLength(6);
    expect(lesson.exercises.map((exercise) => exercise.type)).toEqual([
      "single_choice",
      "numeric_input",
      "ordering",
      "matching",
      "multi_choice",
      "manual_review",
    ]);

    const payload = JSON.stringify(lesson);
    expect(payload).not.toContain("correctIndex");
    expect(payload).not.toContain("correctOrder");
    expect(payload).not.toContain("correctPairs");
    expect(payload).not.toContain("solutionSteps");
    expect(payload).not.toContain('"check"');

    const ex01 = lesson.exercises.find((exercise) => exercise.id === "ex-01");
    expect(ex01).toMatchObject({
      type: "single_choice",
      points: 1,
      hints: ["Начни с $3$ и посчитай ещё $4$: $4, 5, 6, \\ldots$"],
    });
    expect(ex01?.options).toEqual(["$5$", "$6$", "$7$", "$8$"]);
  });

  it("начинает попытку и проверяет ответы серверным engine", async () => {
    const api = await studentApi();
    const attempt = await api.startAttempt({ lessonId: LESSON_ID });
    expect(attempt.status).toBe("in_progress");
    expect(attempt.lessonId).toBe(LESSON_ID);

    const wrong = await api.checkAnswer(LESSON_ID, {
      exerciseId: "ex-01",
      type: "single_choice",
      selectedIndex: 0,
      hintsUsed: 0,
      attemptId: attempt.id,
    });
    expect(wrong).toMatchObject({
      verdict: "incorrect",
      score: 0,
      maxScore: 1,
      correctAnswer: null,
    });
    expect(wrong.feedback.toLowerCase()).not.toContain("7");

    const correct = await api.checkAnswer(LESSON_ID, {
      exerciseId: "ex-01",
      type: "single_choice",
      selectedIndex: 2,
      hintsUsed: 0,
      attemptId: attempt.id,
    });
    expect(correct).toMatchObject({ verdict: "correct", score: 1, maxScore: 1 });
    expect(correct.correctAnswer).toBeNull();
  });

  it("подсказка снижает балл на 25 % и передаётся в check", async () => {
    const api = await studentApi();
    const attempt = await api.startAttempt({ lessonId: LESSON_ID });

    const noHint = await api.checkAnswer(LESSON_ID, {
      exerciseId: "ex-02",
      type: "numeric_input",
      value: "5",
      hintsUsed: 0,
      attemptId: attempt.id,
    });
    expect(noHint.score).toBe(1);

    const withHint = await api.checkAnswer(LESSON_ID, {
      exerciseId: "ex-02",
      type: "numeric_input",
      value: "5,0",
      hintsUsed: 1,
      attemptId: attempt.id,
    });
    expect(withHint).toMatchObject({
      verdict: "correct",
      score: 0.75,
      maxScore: 1,
    });

    const twoHints = await api.checkAnswer(LESSON_ID, {
      exerciseId: "ex-02",
      type: "numeric_input",
      value: "5",
      hintsUsed: 2,
      attemptId: attempt.id,
    });
    expect(twoHints.score).toBe(0.5);
  });

  it("даёт partial для ordering, matching и multi_choice", async () => {
    const api = await studentApi();
    const attempt = await api.startAttempt({ lessonId: LESSON_ID });

    const ordering = await api.checkAnswer(LESSON_ID, {
      exerciseId: "ex-03",
      type: "ordering",
      order: ["1", "3", "8", "5"],
      hintsUsed: 0,
      attemptId: attempt.id,
    });
    expect(ordering).toMatchObject({ verdict: "partial", score: 1, maxScore: 2 });

    const matching = await api.checkAnswer(LESSON_ID, {
      exerciseId: "ex-04",
      type: "matching",
      pairs: [
        ["2 + 3", "5"],
        ["4 + 4", "7"],
        ["6 + 1", "7"],
      ],
      hintsUsed: 0,
      attemptId: attempt.id,
    });
    expect(matching).toMatchObject({ verdict: "partial", score: 2, maxScore: 3 });

    const multiPartial = await api.checkAnswer(LESSON_ID, {
      exerciseId: "ex-05",
      type: "multi_choice",
      selectedIndexes: [0, 1],
      hintsUsed: 0,
      attemptId: attempt.id,
    });
    expect(multiPartial.verdict).toBe("partial");
    expect(multiPartial.score).toBeCloseTo(4 / 3, 4);

    const multiWrong = await api.checkAnswer(LESSON_ID, {
      exerciseId: "ex-05",
      type: "multi_choice",
      selectedIndexes: [0, 2],
      hintsUsed: 0,
      attemptId: attempt.id,
    });
    expect(multiWrong.verdict).toBe("incorrect");
    expect(multiWrong.score).toBe(0);
  });

  it("manual_review не оценивается автоматически", async () => {
    const api = await studentApi();
    const attempt = await api.startAttempt({ lessonId: LESSON_ID });
    const manual = await api.checkAnswer(LESSON_ID, {
      exerciseId: "ex-06",
      type: "manual_review",
      fileName: "work.png",
      hintsUsed: 0,
      attemptId: attempt.id,
    });
    expect(manual).toMatchObject({
      verdict: "manual_review",
      score: 0,
      maxScore: 3,
      correctAnswer: null,
    });
    expect(manual.feedback).toContain("учител");
  });

  it("finish собирает баллы и раскрывает solutionSteps только после завершения", async () => {
    const api = await studentApi();
    const attempt = await api.startAttempt({ lessonId: LESSON_ID });

    await api.submitAnswers(attempt.id, [
      { exerciseId: "ex-01", type: "single_choice", selectedIndex: 2, hintsUsed: 0 },
    ]);
    await api.submitAnswers(attempt.id, [
      { exerciseId: "ex-02", type: "numeric_input", value: "5", hintsUsed: 1 },
    ]);
    await api.submitAnswers(attempt.id, [
      { exerciseId: "ex-03", type: "ordering", order: ["1", "3", "5", "8"], hintsUsed: 0 },
    ]);

    const result = await api.finishAttempt(attempt.id);
    expect(result.status).toBe("finished");
    // Максимум считается по отвеченным заданиям (S-05).
    expect(result.maxScore).toBe(4);
    expect(result.score).toBe(3.75);
    expect(result.answers).toHaveLength(3);

    const ex01 = result.answers.find((item) => item.exerciseId === "ex-01");
    expect(ex01?.verdict).toBe("correct");
    expect(ex01?.solutionSteps.length).toBeGreaterThan(0);
    expect(ex01?.solutionSteps.join(" ")).toContain("Ответ: $7$");

    const untouched = result.answers.find((item) => item.exerciseId === "ex-05");
    expect(untouched).toBeUndefined();

    const again = await api.finishAttempt(attempt.id);
    expect(again.score).toBe(3.75);
    expect(again.finishedAt).toBe(result.finishedAt);

    const fetched = await api.getAttempt(attempt.id);
    expect(fetched.score).toBe(3.75);
    expect(fetched.answers).toHaveLength(3);
  });

  it("возвращает 404/422 в едином конверте", async () => {
    const api = await studentApi();
    await expect(api.getLesson("unknown")).rejects.toMatchObject({
      status: 404,
      code: "lesson_not_found",
    });
    const attempt = await api.startAttempt({ lessonId: LESSON_ID });
    await expect(
      api.checkAnswer(LESSON_ID, {
        exerciseId: "ex-01",
        type: "numeric_input",
        value: "7",
        hintsUsed: 0,
        attemptId: attempt.id,
      }),
    ).rejects.toMatchObject({ status: 422, code: "validation_error" });
    await expect(api.finishAttempt("unknown")).rejects.toMatchObject({
      status: 404,
      code: "attempt_not_found",
    });
  });

  it("урок доступен только после входа", async () => {
    const api = makeApi();
    await expect(api.getLesson(LESSON_ID)).rejects.toMatchObject({ status: 401 });
  });

  it("кэширует GET урока без повторных запросов", async () => {
    const inner = createMockTransport({ latencyMs: 0 });
    let lessonRequests = 0;
    const api = createApi({
      baseUrl: "/api/v1",
      transport: (request) => {
        if (request.method === "GET" && request.url.includes(`/lessons/${LESSON_ID}`)) {
          lessonRequests += 1;
        }
        return inner(request);
      },
    });
    await api.loginStudent({ inviteCode: "MAT-1A", login: "masha", password: "masha123" });

    const [first, second] = await Promise.all([
      api.getLesson(LESSON_ID),
      api.getLesson(LESSON_ID),
    ]);
    const third = await api.getLesson(LESSON_ID);

    expect(lessonRequests).toBe(1);
    expect(first.id).toBe(second.id);
    expect(third.title).toBe(first.title);
  });
});
