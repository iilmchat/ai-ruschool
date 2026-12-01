import { fireEvent, render, screen } from "@testing-library/react";
import { describe, expect, it } from "vitest";
import { Input } from "./Input";

describe("Input", () => {
  it("связывает подпись с полем", () => {
    render(<Input label="Электронная почта" type="email" />);
    const input = screen.getByLabelText("Электронная почта");
    expect(input.getAttribute("type")).toBe("email");
  });

  it("принимает ввод", () => {
    render(<Input label="Логин" />);
    const input = screen.getByLabelText("Логин");
    fireEvent.change(input, { target: { value: "masha" } });
    expect((input as HTMLInputElement).value).toBe("masha");
  });

  it("связывает подсказку и ошибку через aria-describedby", () => {
    render(<Input label="Пароль" hint="Не короче 6 символов" error="Пароль слишком короткий" />);
    const input = screen.getByLabelText("Пароль");
    expect(input.getAttribute("aria-invalid")).toBe("true");
    const describedBy = input.getAttribute("aria-describedby") ?? "";
    const ids = describedBy.split(" ");
    expect(ids).toHaveLength(2);
    for (const id of ids) {
      expect(document.getElementById(id)).not.toBeNull();
    }
    expect(screen.getByRole("alert").textContent).toContain("Пароль слишком короткий");
  });

  it("помечает необязательное поле", () => {
    render(<Input label="Комментарий" optional />);
    expect(screen.getByText(/необязательно/)).toBeDefined();
  });
});
