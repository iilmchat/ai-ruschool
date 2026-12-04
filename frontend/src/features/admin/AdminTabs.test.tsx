import { fireEvent, render, screen } from "@testing-library/react";
import { describe, expect, it, vi } from "vitest";
import { AdminTabs } from "./AdminTabs";

const counts = { users: 5, classes: 2, providers: 3, quotas: 3, audit: 12 };

describe("AdminTabs", () => {
  it("показывает пять табов со счётчиками и aria-selected", () => {
    render(<AdminTabs active="users" onChange={vi.fn()} counts={counts} />);
    expect(screen.getByRole("tablist", { name: "Разделы админки" })).toBeDefined();
    const tabs = screen.getAllByRole("tab");
    expect(tabs).toHaveLength(5);
    expect(tabs.map((tab) => tab.textContent)).toEqual([
      expect.stringContaining("Пользователи"),
      expect.stringContaining("Классы"),
      expect.stringContaining("Провайдеры LLM"),
      expect.stringContaining("Квоты"),
      expect.stringContaining("Аудит"),
    ]);
    expect(tabs[0].getAttribute("aria-selected")).toBe("true");
    expect(tabs[0].getAttribute("tabindex")).toBe("0");
    expect(tabs[1].getAttribute("tabindex")).toBe("-1");
    expect(tabs[0].textContent).toContain("5");
  });

  it("переключает стрелками, Home и End с roving tabindex", () => {
    const onChange = vi.fn();
    const { rerender } = render(
      <AdminTabs active="users" onChange={onChange} counts={counts} />,
    );
    const users = screen.getByRole("tab", { name: /Пользователи/ });
    users.focus();

    fireEvent.keyDown(users, { key: "ArrowRight" });
    expect(onChange).toHaveBeenCalledWith("classes");
    expect(document.activeElement?.id).toBe("admin-tab-classes");

    rerender(<AdminTabs active="classes" onChange={onChange} counts={counts} />);
    const classes = screen.getByRole("tab", { name: /Классы/ });
    expect(classes.getAttribute("aria-selected")).toBe("true");

    fireEvent.keyDown(classes, { key: "End" });
    expect(onChange).toHaveBeenCalledWith("audit");
    fireEvent.keyDown(classes, { key: "Home" });
    expect(onChange).toHaveBeenCalledWith("users");
  });

  it("клик по табу вызывает onChange", () => {
    const onChange = vi.fn();
    render(<AdminTabs active="users" onChange={onChange} counts={counts} />);
    fireEvent.click(screen.getByRole("tab", { name: /Квоты/ }));
    expect(onChange).toHaveBeenCalledWith("quotas");
  });
});
