import { render, screen } from "@testing-library/react";
import { MemoryRouter, Route, Routes } from "react-router-dom";
import { afterEach, describe, expect, it, vi } from "vitest";
import { api, type CourseDetail } from "../../shared/api";
import { CoursePage } from "./CoursePage";

const course: CourseDetail = {
  id: "course-math-7-advanced",
  subject: "math",
  grade: 7,
  level: "advanced",
  version: "v1",
  title: "Математика, 7 класс (углублённый)",
  units: [
    {
      id: "unit-advanced-proof",
      slug: "proof-basics",
      order: 1,
      title: "Основы доказательств",
      lessons: [
        { id: "adv-7-proof-01", slug: "adv-7-proof-01", title: "Что такое доказательство" },
        { id: "adv-7-proof-02", slug: "adv-7-proof-02", title: "Прямое доказательство" },
      ],
    },
  ],
};

function renderPage(state?: { level: string }) {
  return render(
    <MemoryRouter
      initialEntries={[
        {
          pathname: "/courses/course-math-7-advanced",
          state,
        },
      ]}
    >
      <Routes>
        <Route path="/courses/:courseId" element={<CoursePage />} />
      </Routes>
    </MemoryRouter>,
  );
}

afterEach(() => {
  vi.restoreAllMocks();
});

describe("CoursePage", () => {
  it("показывает уровень в заголовке и у каждого урока", async () => {
    vi.spyOn(api, "getCourse").mockResolvedValue(course);
    renderPage({ level: "advanced" });

    expect(
      await screen.findByRole("heading", { level: 1, name: "Математика, 7 класс (углублённый)" }),
    ).toBeDefined();
    expect(screen.getAllByText("углублённый").length).toBeGreaterThanOrEqual(3);
    expect(screen.getByRole("heading", { level: 2, name: "Основы доказательств" })).toBeDefined();
    expect(screen.getByRole("link", { name: /Назад в каталог/ }).getAttribute("href")).toBe(
      "/catalog?level=advanced",
    );
  });

  it("для base-курса показывает нейтральный уровень", async () => {
    vi.spyOn(api, "getCourse").mockResolvedValue({
      ...course,
      id: "course-math-1",
      level: "base",
      title: "Математика, 1 класс",
      units: [],
    });
    renderPage();
    expect(await screen.findByText("базовый")).toBeDefined();
    expect(screen.getByRole("heading", { level: 1, name: "Математика, 1 класс" })).toBeDefined();
  });
});
