import { fireEvent, render, screen } from "@testing-library/react";
import { MemoryRouter } from "react-router-dom";
import { describe, expect, it, vi } from "vitest";
import type { AttemptResult, LessonDetail } from "../../shared/api";
import { MasteryWidget } from "./MasteryWidget";
import { ResultScreen } from "./ResultScreen";

const lesson: LessonDetail = {
  id: "math-g1-u1-l01",
  subject: "math",
  grade: 1,
  unit: "numbers-1-10",
  title: "Счёт от 1 до 10. Сложение в пределах 10",
  objectives: ["Ученик складывает числа в пределах 10"],
  estimatedMinutes: 35,
  blocks: [],
  homework: [],
  exercises: [
    {
      id: "ex-01",
      type: "single_choice",
      prompt: "Сколько будет 3 + 4?",
      points: 1,
      difficulty: "easy",
      hints: [],
      options: ["5", "6", "7", "8"],
    },
    {
      id: "ex-02",
      type: "numeric_input",
      prompt: "Вычисли: 7 − 2 = ?",
      points: 2,
      difficulty: "easy",
      hints: [],
    },
  ],
};

const result: AttemptResult = {
  id: "attempt-1",
  lessonId: lesson.id,
  status: "finished",
  startedAt: "2026-12-01T10:00:00Z",
  finishedAt: "2026-12-01T10:10:00Z",
  score: 2.75,
  maxScore: 3,
  answers: [
    {
      exerciseId: "ex-01",
      verdict: "correct",
      score: 1,
      maxScore: 1,
      hintsUsed: 1,
      feedback: "Отличная работа!",
      solutionSteps: ["3 + 4: считаем от 3 ещё четыре — 4, 5, 6, 7.", "Ответ: 7."],
    },
    {
      exerciseId: "ex-02",
      verdict: "partial",
      score: 1.75,
      maxScore: 2,
      hintsUsed: 0,
      feedback: "Проверь остальное.",
      solutionSteps: [],
    },
  ],
};

describe("экран результата", () => {
  it("показывает баллы, вердикты и разбор solutionSteps", () => {
    render(
      <MemoryRouter>
        <ResultScreen lesson={lesson} exercises={lesson.exercises} result={result} onRestart={vi.fn()} />
      </MemoryRouter>,
    );

    expect(screen.getByRole("heading", { level: 1, name: "Результат урока" })).toBeDefined();
    expect(screen.getByText("2,75 из 3")).toBeDefined();
    expect(screen.getByText("92 %")).toBeDefined();

    expect(screen.getByRole("heading", { level: 2, name: "Разбор заданий" })).toBeDefined();
    expect(screen.getByText("Верно · Баллы: 1 из 1")).toBeDefined();
    expect(screen.getByText("Частично верно · Баллы: 1,75 из 2")).toBeDefined();
    expect(screen.getByText("3 + 4: считаем от 3 ещё четыре — 4, 5, 6, 7.")).toBeDefined();
    expect(screen.getAllByRole("heading", { level: 4, name: "Как решать" })).toHaveLength(2);
  });

  it("ведёт на домашнее задание и умеет начать заново", () => {
    const onRestart = vi.fn();
    render(
      <MemoryRouter>
        <ResultScreen lesson={lesson} exercises={lesson.exercises} result={result} onRestart={onRestart} />
      </MemoryRouter>,
    );

    const homework = screen.getByRole("link", { name: "Домашнее задание" });
    expect(homework.getAttribute("href")).toBe("/homework");

    fireEvent.click(screen.getByRole("button", { name: "К уроку" }));
    expect(onRestart).toHaveBeenCalledTimes(1);
  });

  it("разбор пустого задания показывает мягкую заглушку", () => {
    render(
      <MemoryRouter>
        <ResultScreen lesson={lesson} exercises={lesson.exercises} result={result} onRestart={vi.fn()} />
      </MemoryRouter>,
    );
    expect(screen.getByText("Разбор появится позже.")).toBeDefined();
  });
});

describe("виджет мастерства", () => {
  it("показывает предварительный прогресс", () => {
    render(<MasteryWidget score={2.75} maxScore={3} checked={2} total={2} />);
    expect(screen.getByRole("heading", { name: "Мастерство" })).toBeDefined();
    const progress = screen.getByRole("progressbar");
    expect(progress.getAttribute("aria-valuenow")).toBe("2.75");
    expect(progress.getAttribute("aria-valuemax")).toBe("3");
    expect(screen.getByText("Проверено заданий: 2 из 2")).toBeDefined();
    expect(screen.getByText(/предварительная оценка/)).toBeDefined();
  });
});
