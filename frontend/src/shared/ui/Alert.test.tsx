import { render, screen } from "@testing-library/react";
import { describe, expect, it } from "vitest";
import { Alert } from "./Alert";

describe("Alert", () => {
  it("объявляет ошибку сразу", () => {
    render(<Alert variant="error">Неверный пароль</Alert>);
    expect(screen.getByRole("alert").textContent).toContain("Неверный пароль");
  });

  it("объявляет предупреждение сразу", () => {
    render(<Alert variant="warning">Проверьте код класса</Alert>);
    expect(screen.getByRole("alert")).toBeDefined();
  });

  it("спокойные сообщения объявляет вежливо", () => {
    render(<Alert variant="info">Добро пожаловать</Alert>);
    expect(screen.getByRole("status").textContent).toContain("Добро пожаловать");
  });

  it("успех объявляется вежливо и имеет свой стиль", () => {
    render(<Alert variant="success">Готово</Alert>);
    const status = screen.getByRole("status");
    expect(status.className).toContain("ui-alert--success");
  });
});
