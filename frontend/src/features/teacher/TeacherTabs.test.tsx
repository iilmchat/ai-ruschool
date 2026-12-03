import { fireEvent, render, screen } from "@testing-library/react";
import { describe, expect, it, vi } from "vitest";
import { TeacherTabs } from "./TeacherTabs";

const counts = { overview: 12, assignments: 4, review: 3 };

describe("TeacherTabs", () => {
  it("показывает три таба со счётчиками и aria-selected", () => {
    render(<TeacherTabs active="overview" onChange={vi.fn()} counts={counts} />);
    expect(screen.getByRole("tablist", { name: "Разделы кабинета" })).toBeDefined();
    const tabs = screen.getAllByRole("tab");
    expect(tabs).toHaveLength(3);
    expect(tabs[0].getAttribute("aria-selected")).toBe("true");
    expect(tabs[1].getAttribute("aria-selected")).toBe("false");
    expect(tabs[0].textContent).toContain("12");
    expect(tabs[2].textContent).toContain("3");
    expect(tabs[1].getAttribute("tabindex")).toBe("-1");
  });

  it("переключает стрелками, Home и End и переносит фокус", () => {
    const onChange = vi.fn();
    const { rerender } = render(
      <TeacherTabs active="overview" onChange={onChange} counts={counts} />,
    );
    const overview = screen.getByRole("tab", { name: /Обзор/ });
    overview.focus();

    fireEvent.keyDown(overview, { key: "ArrowRight" });
    expect(onChange).toHaveBeenCalledWith("assignments");
    expect(document.activeElement?.id).toBe("teacher-tab-assignments");

    rerender(<TeacherTabs active="assignments" onChange={onChange} counts={counts} />);
    const assignments = screen.getByRole("tab", { name: /Назначения/ });
    expect(assignments.getAttribute("aria-selected")).toBe("true");

    fireEvent.keyDown(assignments, { key: "End" });
    expect(onChange).toHaveBeenCalledWith("review");
    fireEvent.keyDown(assignments, { key: "Home" });
    expect(onChange).toHaveBeenCalledWith("overview");
  });

  it("клик по табу вызывает onChange", () => {
    const onChange = vi.fn();
    render(<TeacherTabs active="overview" onChange={onChange} counts={counts} />);
    fireEvent.click(screen.getByRole("tab", { name: /Очередь ревью/ }));
    expect(onChange).toHaveBeenCalledWith("review");
  });
});
