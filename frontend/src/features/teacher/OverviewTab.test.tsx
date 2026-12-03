import { fireEvent, render, screen } from "@testing-library/react";
import { describe, expect, it } from "vitest";
import type { ClassDashboard } from "../../shared/api";
import { OverviewTab } from "./OverviewTab";

const dashboard: ClassDashboard = {
  classId: "c-1",
  className: "1 «А»",
  memberCount: 3,
  consentsGranted: 2,
  consentsPending: 1,
  assignmentsCount: 2,
  averageMastery: 0.6,
  activeStudents: 2,
  students: [
    {
      studentId: "u-1",
      displayName: "Маша",
      joinedAt: "2026-09-01T00:00:00Z",
      consentStatus: "granted",
      attemptsCount: 3,
      masteryAvg: 0.8,
      lastActivityAt: new Date().toISOString(),
    },
    {
      studentId: "u-2",
      displayName: "Петя",
      joinedAt: "2026-09-01T00:00:00Z",
      consentStatus: "granted",
      attemptsCount: 1,
      masteryAvg: 0.3,
      lastActivityAt: new Date().toISOString(),
    },
    {
      studentId: "u-3",
      displayName: "Олег",
      joinedAt: "2026-09-01T00:00:00Z",
      consentStatus: "pending",
      attemptsCount: 0,
      masteryAvg: 0.7,
      lastActivityAt: null,
    },
  ],
};

describe("OverviewTab", () => {
  it("показывает метрики и бейджи «требует внимания»", () => {
    const { container } = render(<OverviewTab dashboard={dashboard} />);
    expect(screen.getByText("Сдали / активны")).toBeDefined();
    expect(screen.getByText("2 из 3")).toBeDefined();
    expect(screen.getByText("60 %")).toBeDefined();
    expect(container.querySelectorAll(".badge--attention")).toHaveLength(4); // table + cards
    expect(screen.getAllByText("Требует внимания").length).toBeGreaterThan(0);
  });

  it("ищет по имени и показывает пустой результат", () => {
    const { container } = render(<OverviewTab dashboard={dashboard} />);
    fireEvent.change(screen.getByLabelText("Поиск по имени"), {
      target: { value: "пет" },
    });
    expect(container.querySelectorAll("tbody tr")).toHaveLength(1);
    expect(screen.getAllByText("Петя").length).toBeGreaterThan(0);

    fireEvent.change(screen.getByLabelText("Поиск по имени"), {
      target: { value: "нет такого" },
    });
    expect(screen.getByText("Никого не нашли по запросу.")).toBeDefined();
  });

  it("сортирует по mastery и меняет направление", () => {
    const { container } = render(<OverviewTab dashboard={dashboard} />);
    fireEvent.change(screen.getByLabelText("Сортировать"), {
      target: { value: "mastery" },
    });
    let rows = Array.from(container.querySelectorAll("tbody tr"));
    expect(rows[0].textContent).toContain("Петя");
    expect(rows[2].textContent).toContain("Маша");

    fireEvent.click(screen.getByRole("button", { name: "По возрастанию" }));
    rows = Array.from(container.querySelectorAll("tbody tr"));
    expect(rows[0].textContent).toContain("Маша");
  });

  it("показывает пустое состояние без учеников", () => {
    render(<OverviewTab dashboard={{ ...dashboard, memberCount: 0, students: [] }} />);
    expect(screen.getByText("В классе пока нет учеников.")).toBeDefined();
  });
});
