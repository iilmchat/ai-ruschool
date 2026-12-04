import { fireEvent, render, screen, waitFor } from "@testing-library/react";
import { MemoryRouter } from "react-router-dom";
import { afterEach, describe, expect, it, vi } from "vitest";
import { api, type CourseSummary } from "../../shared/api";
import { CatalogPage } from "./CatalogPage";

function course(
  id: string,
  title: string,
  level: CourseSummary["level"],
): CourseSummary {
  return {
    id,
    subject: "math",
    grade: 7,
    level,
    version: "v1",
    title,
    unitsCount: 1,
    lessonsCount: level === "advanced" ? 5 : 1,
  };
}

const courses: CourseSummary[] = [
  ...Array.from({ length: 29 }, (_, index) =>
    course(`base-${index + 1}`, `Базовый курс ${index + 1}`, "base"),
  ),
  course("advanced-1", "Математика, 7 класс (углублённый)", "advanced"),
];

function renderPage(path = "/catalog") {
  return render(
    <MemoryRouter initialEntries={[path]}>
      <CatalogPage />
    </MemoryRouter>,
  );
}

afterEach(() => {
  vi.restoreAllMocks();
});

describe("CatalogPage", () => {
  it("показывает 30 курсов и счётчики уровней", async () => {
    vi.spyOn(api, "listCourses").mockResolvedValue(courses);
    const { container } = renderPage();

    expect(await screen.findByRole("heading", { level: 1, name: "Каталог курсов" })).toBeDefined();
    expect(screen.getByRole("button", { name: "Все 30" })).toBeDefined();
    expect(screen.getByRole("button", { name: "Базовый 29" })).toBeDefined();
    expect(screen.getByRole("button", { name: "Углублённый 1" })).toBeDefined();
    expect(container.querySelectorAll(".course-card")).toHaveLength(30);
    expect(screen.getByRole("heading", { level: 2, name: "Базовые курсы" })).toBeDefined();
    expect(screen.getByRole("heading", { level: 2, name: "Углублённые курсы" })).toBeDefined();
  });

  it("фильтр «Углублённый» оставляет только advanced-курс", async () => {
    vi.spyOn(api, "listCourses").mockResolvedValue(courses);
    const { container } = renderPage();

    await screen.findByText("Математика, 7 класс (углублённый)");
    fireEvent.click(screen.getByRole("button", { name: "Углублённый 1" }));

    await waitFor(() => expect(container.querySelectorAll(".course-card")).toHaveLength(1));
    expect(screen.getByText("Математика, 7 класс (углублённый)")).toBeDefined();
    expect(screen.queryByText("Базовый курс 1")).toBeNull();
    expect(screen.getByRole("button", { name: "Углублённый 1" }).getAttribute("aria-pressed")).toBe(
      "true",
    );
  });

  it("восстанавливает фильтр из ?level=advanced", async () => {
    vi.spyOn(api, "listCourses").mockResolvedValue(courses);
    const { container } = renderPage("/catalog?level=advanced");

    await screen.findByText("Математика, 7 класс (углублённый)");
    expect(container.querySelectorAll(".course-card")).toHaveLength(1);
    expect(screen.getByRole("button", { name: "Углублённый 1" }).getAttribute("aria-pressed")).toBe(
      "true",
    );
  });
});
