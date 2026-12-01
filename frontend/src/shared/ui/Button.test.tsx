import { fireEvent, render, screen } from "@testing-library/react";
import { describe, expect, it, vi } from "vitest";
import { Button } from "./Button";

describe("Button", () => {
  it("рендерит подпись и вызывает обработчик", () => {
    const onClick = vi.fn();
    render(<Button onClick={onClick}>Сохранить</Button>);
    fireEvent.click(screen.getByRole("button", { name: "Сохранить" }));
    expect(onClick).toHaveBeenCalledTimes(1);
  });

  it("в состоянии загрузки блокируется и объявляет aria-busy", () => {
    const onClick = vi.fn();
    render(
      <Button loading onClick={onClick}>
        Отправляем…
      </Button>,
    );
    const button = screen.getByRole("button", { name: /Отправляем/ });
    expect(button.getAttribute("aria-busy")).toBe("true");
    expect((button as HTMLButtonElement).disabled).toBe(true);
    fireEvent.click(button);
    expect(onClick).not.toHaveBeenCalled();
    expect(screen.getByRole("status")).toBeDefined();
  });

  it("поддерживает варианты, размер и ширину", () => {
    render(
      <Button variant="secondary" size="lg" fullWidth>
        Далее
      </Button>,
    );
    const button = screen.getByRole("button", { name: "Далее" });
    expect(button.className).toContain("ui-button--secondary");
    expect(button.className).toContain("ui-button--lg");
    expect(button.className).toContain("ui-button--full");
  });
});
