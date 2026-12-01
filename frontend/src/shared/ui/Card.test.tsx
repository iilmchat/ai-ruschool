import { render, screen } from "@testing-library/react";
import { describe, expect, it } from "vitest";
import { Card } from "./Card";

describe("Card", () => {
  it("рендерит заголовок второго уровня и содержимое", () => {
    render(
      <Card title="Мой класс">
        <p>1 «А», три ученика</p>
      </Card>,
    );
    expect(screen.getByRole("heading", { level: 2, name: "Мой класс" })).toBeDefined();
    expect(screen.getByText("1 «А», три ученика")).toBeDefined();
  });

  it("получает доступное имя по заголовку", () => {
    render(
      <Card title="Домашнее задание">
        <p>Пока пусто</p>
      </Card>,
    );
    expect(screen.getByRole("region", { name: "Домашнее задание" })).toBeDefined();
  });

  it("рендерит действия", () => {
    render(
      <Card title="Урок" actions={<button type="button">Открыть</button>}>
        <p>Тема</p>
      </Card>,
    );
    expect(screen.getByRole("button", { name: "Открыть" })).toBeDefined();
  });

  it("работает без заголовка", () => {
    render(<Card>Просто содержимое</Card>);
    expect(screen.queryByRole("heading")).toBeNull();
  });
});
