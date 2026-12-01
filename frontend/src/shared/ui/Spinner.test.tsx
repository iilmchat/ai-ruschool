import { render, screen } from "@testing-library/react";
import { describe, expect, it } from "vitest";
import { Spinner, SpinnerBlock } from "./Spinner";

describe("Spinner", () => {
  it("объявляет загрузку через role=status", () => {
    render(<Spinner />);
    expect(screen.getByRole("status").textContent).toBe("Загрузка…");
  });

  it("поддерживает собственный текст", () => {
    render(<Spinner label="Открываем класс…" />);
    expect(screen.getByRole("status").textContent).toBe("Открываем класс…");
  });

  it("рендерит крупный блочный индикатор", () => {
    render(<SpinnerBlock />);
    expect(screen.getByRole("status").className).toContain("ui-spinner--lg");
  });
});
