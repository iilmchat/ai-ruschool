import { render, screen } from "@testing-library/react";
import { MemoryRouter } from "react-router-dom";
import { describe, expect, it } from "vitest";
import { BottomNav } from "./BottomNav";

describe("BottomNav", () => {
  it("показывает три ссылки и aria-current на активной", () => {
    render(
      <MemoryRouter initialEntries={["/progress"]}>
        <BottomNav />
      </MemoryRouter>,
    );
    const nav = screen.getByRole("navigation", { name: "Мобильная навигация" });
    expect(nav).toBeDefined();
    expect(screen.getAllByRole("link")).toHaveLength(3);
    const progress = screen.getByRole("link", { name: /Прогресс/ });
    expect(progress.getAttribute("href")).toBe("/progress");
    expect(progress.getAttribute("aria-current")).toBe("page");
    expect(screen.getByRole("link", { name: /Главная/ }).getAttribute("aria-current")).toBeNull();
  });
});
