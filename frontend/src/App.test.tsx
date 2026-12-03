import { fireEvent, render, screen, waitFor } from "@testing-library/react";
import { beforeEach, describe, expect, it } from "vitest";
import App from "./App";
import { api } from "./shared/api";

function renderAt(route: string) {
  window.history.pushState({}, "", route);
  return render(<App />);
}

function fill(label: string, value: string): void {
  fireEvent.change(screen.getByLabelText(label), { target: { value } });
}

beforeEach(() => {
  sessionStorage.clear();
  api.setAccessToken(null);
  window.history.pushState({}, "", "/");
});

describe("Оболочка SPA (S-07)", () => {
  it("гость видит публичную главную, skip-link и main", async () => {
    renderAt("/");

    expect(
      await screen.findByRole("heading", { level: 1, name: "Учиться — это интересно!" }),
    ).toBeDefined();
    expect(
      screen
        .getByRole("link", { name: "Перейти к содержимому" })
        .getAttribute("href"),
    ).toBe("#main");
    expect(document.querySelector("main#main")).not.toBeNull();
    const brand = screen.getByRole("link", { name: "ai-ruschool" });
    expect(brand.getAttribute("href")).toBe("/");
    const logo = brand.querySelector("img.brand__logo");
    expect(logo?.getAttribute("src")).toBe("/brand/logo-icon.svg");
    expect(logo?.getAttribute("alt")).toBe("");
    expect(logo?.getAttribute("aria-hidden")).toBe("true");
    expect(logo?.getAttribute("width")).toBe("28");
    expect(logo?.getAttribute("height")).toBe("28");
    await waitFor(() =>
      expect(screen.getByRole("navigation", { name: "Основная навигация" })).toBeDefined(),
    );
  });

  it("гостя с защищённого маршрута уводит на вход", async () => {
    renderAt("/dashboard");
    expect(
      await screen.findByRole("heading", { level: 1, name: "Вход" }),
    ).toBeDefined();
  });

  it("вход ученика по инвайт-коду ведёт на дашборд", async () => {
    renderAt("/join");
    await screen.findByLabelText("Код класса");

    fill("Код класса", "MAT-1A");
    fill("Логин", "masha");
    fill("Пароль", "masha123");
    fireEvent.click(screen.getByRole("button", { name: "Войти в класс" }));

    expect(
      await screen.findByRole("heading", { level: 1, name: "Моя главная" }, { timeout: 3000 }),
    ).toBeDefined();
    expect(screen.getByText(/Привет, Маша!/)).toBeDefined();
    expect(screen.getByText("Ученик")).toBeDefined();
    expect(screen.queryByRole("link", { name: "Кабинет учителя" })).toBeNull();
  });

  it("неверный пароль показывает дружелюбную ошибку", async () => {
    renderAt("/login");

    fill("Электронная почта", "teacher@ruschool.dev");
    fill("Пароль", "wrong-password");
    fireEvent.click(screen.getByRole("button", { name: "Войти" }));

    expect(
      await screen.findByText("Не получилось войти. Проверьте email и пароль."),
    ).toBeDefined();
    expect(screen.getByRole("heading", { level: 1, name: "Вход" })).toBeDefined();
  });

  it("пустая форма ученика подсвечивает поля и ставит фокус на первое", async () => {
    renderAt("/join");

    fireEvent.click(screen.getByRole("button", { name: "Войти в класс" }));

    expect(screen.getByText("Введите код класса")).toBeDefined();
    expect(screen.getByText("Введите логин")).toBeDefined();
    expect(screen.getByText("Введите пароль")).toBeDefined();
    expect(document.activeElement).toBe(screen.getByLabelText("Код класса"));
  });

  it("регистрация учителя открывает кабинет класса", async () => {
    renderAt("/register");
    await screen.findByLabelText("Как вас зовут");

    fill("Как вас зовут", "Ирина Сергеевна");
    fill("Электронная почта", "irina.teacher@ruschool.dev");
    fill("Пароль", "school2026");
    fireEvent.click(screen.getByRole("button", { name: "Создать аккаунт" }));

    expect(
      await screen.findByRole("heading", { level: 1, name: "Моя главная" }, { timeout: 3000 }),
    ).toBeDefined();
    expect(screen.getByText(/Привет, Ирина Сергеевна!/)).toBeDefined();
    expect(screen.getByText("Учитель")).toBeDefined();
  });

  it("учитель входит и видит класс с инвайт-кодом", async () => {
    renderAt("/login");

    fill("Электронная почта", "teacher@ruschool.dev");
    fill("Пароль", "teacher123");
    fireEvent.click(screen.getByRole("button", { name: "Войти" }));
    await screen.findByRole("heading", { level: 1, name: "Моя главная" }, { timeout: 3000 });

    fireEvent.click(screen.getByRole("link", { name: "Кабинет учителя" }));

    expect(
      await screen.findByRole("heading", { level: 1, name: "Кабинет учителя" }),
    ).toBeDefined();
    expect(await screen.findByRole("tab", { name: /Обзор/ })).toBeDefined();
    expect(
      await screen.findByRole("heading", { level: 3, name: "Ученики" }, { timeout: 3000 }),
    ).toBeDefined();
    expect(screen.getByText("MAT-1A")).toBeDefined();
  });

  it("неизвестный маршрут показывает доброжелательную 404", async () => {
    renderAt("/such-page");
    expect(
      await screen.findByRole("heading", { level: 1, name: "Страница потерялась" }),
    ).toBeDefined();
  });
});
