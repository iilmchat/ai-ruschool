import { fireEvent, render, screen, waitFor } from "@testing-library/react";
import { MemoryRouter } from "react-router-dom";
import { afterEach, describe, expect, it, vi } from "vitest";
import { api, type Progress } from "../../shared/api";
import { ProgressPage } from "./ProgressPage";

const progress: Progress = {
  studentId: "u-masha",
  total: 3,
  averageMastery: (0.85 + 0.4 + 0.9) / 3,
  items: [
    {
      lessonId: "math-1",
      lessonSlug: "math-g1-u1-l01",
      lessonTitle: "Счёт от 1 до 10",
      mastery: 0.85,
      attemptsCount: 2,
      lastActivityAt: "2026-12-03T10:00:00Z",
    },
    {
      lessonId: "rus-1",
      lessonSlug: "rus-g1-u1-l01",
      lessonTitle: "Звуки и буквы",
      mastery: 0.4,
      attemptsCount: 1,
      lastActivityAt: "2026-12-02T10:00:00Z",
    },
    {
      lessonId: "lit-1",
      lessonSlug: "lit-g1-u1-l01",
      lessonTitle: "Сказки и рассказы",
      mastery: 0.9,
      attemptsCount: 2,
      lastActivityAt: "2026-12-01T10:00:00Z",
    },
  ],
};

function renderPage() {
  return render(
    <MemoryRouter>
      <ProgressPage />
    </MemoryRouter>,
  );
}

afterEach(() => {
  vi.restoreAllMocks();
});

describe("ProgressPage", () => {
  it("показывает сводку, статусы и список уроков", async () => {
    vi.spyOn(api, "getMyProgress").mockResolvedValue(progress);
    const { container } = renderPage();

    expect(await screen.findByText("Среднее освоение")).toBeDefined();
    expect(screen.getByText("72 %")).toBeDefined();
    expect(screen.getAllByText("Освоено").length).toBeGreaterThan(0);
    expect(screen.getAllByText("В процессе").length).toBeGreaterThan(0);
    expect(container.querySelectorAll(".progress-item")).toHaveLength(3);
    expect(screen.getByText("Счёт от 1 до 10")).toBeDefined();
    expect(screen.getByText("освоение ≥ 80 %")).toBeDefined();
    expect(screen.getAllByLabelText("Освоено (освоение ≥ 80 %)").length).toBeGreaterThan(0);
  });

  it("фильтрует по предметам", async () => {
    vi.spyOn(api, "getMyProgress").mockResolvedValue(progress);
    const { container } = renderPage();
    await screen.findByText("Среднее освоение");

    fireEvent.click(screen.getByRole("button", { name: "Математика" }));
    await waitFor(() => expect(container.querySelectorAll(".progress-item")).toHaveLength(1));
    expect(screen.getByText("Счёт от 1 до 10")).toBeDefined();

    fireEvent.click(screen.getByRole("button", { name: "Русский" }));
    await waitFor(() => expect(container.querySelectorAll(".progress-item")).toHaveLength(1));
    expect(screen.getByText("Звуки и буквы")).toBeDefined();

    fireEvent.click(screen.getByRole("button", { name: "Литература" }));
    await waitFor(() => expect(container.querySelectorAll(".progress-item")).toHaveLength(1));
    expect(screen.getByText("Сказки и рассказы")).toBeDefined();
  });

  it("показывает пустое состояние без прогресса", async () => {
    vi.spyOn(api, "getMyProgress").mockResolvedValue({
      studentId: "u-masha",
      items: [],
      total: 0,
      averageMastery: 0,
    });
    renderPage();
    expect(await screen.findByText("Пройди первый урок")).toBeDefined();
    expect(screen.getByRole("link", { name: "К урокам" })).toBeDefined();
  });
});
