import { expect, test } from "@playwright/test";
import { LESSON_URL, PNG_1X1, loginStudent } from "./helpers";

/**
 * Сквозной путь S-08: урок → все типы заданий → подсказка → проверка →
 * финиш → разбор. Мок-API, реальный backend не нужен.
 */
test("ученик проходит урок, видит подсказку и разбор после финиша", async ({ page }) => {
  await loginStudent(page);
  await page.goto(LESSON_URL);

  await expect(
    page.getByRole("heading", {
      level: 1,
      name: "Счёт от 1 до 10. Сложение в пределах 10",
    }),
  ).toBeVisible();
  await expect(page.getByRole("heading", { level: 2, name: "Задание 1" })).toBeVisible();

  // До finish разбора (solutionSteps) в DOM нет.
  await expect(page.locator(".result-solution")).toHaveCount(0);
  await expect(page.getByRole("heading", { name: "Как решать" })).toHaveCount(0);

  // ex-01: single_choice + подсказка (балл снижается на 25 %).
  const ex1 = page.getByRole("region", { name: "Задание 1" });
  await ex1.getByRole("radio", { name: "7" }).check();
  await ex1.getByRole("button", { name: "Подсказка 1 из 1" }).click();
  await expect(ex1.locator(".hint-list")).toContainText("Начни");
  await expect(ex1.getByText("Открыто подсказок: 1")).toBeVisible();
  await ex1.getByRole("button", { name: "Проверить", exact: true }).click();
  await expect(ex1.getByText("Верно.")).toBeVisible();
  await expect(ex1.getByText("Баллы: 0,75 из 1")).toBeVisible();

  // ex-02: numeric_input с клавиатуры.
  const ex2 = page.getByRole("region", { name: "Задание 2" });
  await ex2.getByLabel("Твой ответ").fill("5");
  await ex2.getByRole("button", { name: "Проверить", exact: true }).click();
  await expect(ex2.getByText("Баллы: 1 из 1")).toBeVisible();

  // ex-03: ordering кнопками «Выше/Ниже» (клавиатурно-доступно).
  const ex3 = page.getByRole("region", { name: "Задание 3" });
  await ex3.getByRole("button", { name: "Поднять «1» выше" }).click();
  await ex3.getByRole("button", { name: "Поднять «1» выше" }).click();
  await ex3.getByRole("button", { name: "Поднять «1» выше" }).click();
  await ex3.getByRole("button", { name: "Опустить «8» ниже" }).click();
  await ex3.getByRole("button", { name: "Опустить «8» ниже" }).click();
  await expect(ex3.locator(".order-item__value")).toHaveText(["1", "3", "5", "8"]);
  await ex3.getByRole("button", { name: "Проверить", exact: true }).click();
  await expect(ex3.getByText("Баллы: 2 из 2")).toBeVisible();

  // ex-04: matching через выпадающие списки с KaTeX-вариантами.
  const ex4 = page.getByRole("region", { name: "Задание 4" });
  for (const [left, right] of [
    ["2 + 3", "5"],
    ["4 + 4", "8"],
    ["6 + 1", "7"],
  ]) {
    await ex4.getByRole("combobox", { name: left }).click();
    await ex4.getByRole("option", { name: right, exact: true }).click();
  }
  await ex4.getByRole("button", { name: "Проверить", exact: true }).click();
  await expect(ex4.getByText("Баллы: 3 из 3")).toBeVisible();

  // ex-05: multi_choice.
  const ex5 = page.getByRole("region", { name: "Задание 5" });
  await ex5.getByRole("checkbox", { name: "2 + 4" }).check();
  await ex5.getByRole("checkbox", { name: "3 + 3" }).check();
  await ex5.getByRole("checkbox", { name: "6 + 0" }).check();
  await ex5.getByRole("button", { name: "Проверить", exact: true }).click();
  await expect(ex5.getByText("Баллы: 2 из 2")).toBeVisible();

  // ex-06: manual_review — файл с превью, отправка появится в S-06.
  const ex6 = page.getByRole("region", { name: "Задание 6" });
  await ex6.locator('input[type="file"]').setInputFiles({
    name: "work.png",
    mimeType: "image/png",
    buffer: PNG_1X1,
  });
  await expect(ex6.getByAltText("Предпросмотр работы")).toBeVisible();
  await expect(ex6.getByText("Выбрано: work.png")).toBeVisible();
  await ex6.getByRole("button", { name: "Проверить", exact: true }).click();
  await expect(ex6.getByText("На проверке.")).toBeVisible();

  // Сводка до финиша: 0,75 + 1 + 2 + 3 + 2 + 0 = 8,75 из 12.
  await expect(
    page.locator(".lesson-progress__summary").getByText("Баллы: 8,75 из 12"),
  ).toBeVisible();

  await page.getByRole("button", { name: "Завершить урок" }).click();
  await expect(page.getByRole("heading", { level: 1, name: "Результат урока" })).toBeVisible();
  await expect(page.getByText("8,75 из 12")).toBeVisible();
  await expect(page.getByText("73 %")).toBeVisible();

  // Разбор раскрыт только после finish.
  await expect(page.locator(".result-solution .katex").first()).toBeVisible();
  await expect(page.getByRole("heading", { name: "Как решать" })).toHaveCount(6);
  await expect(page.getByText("Частично верно")).toHaveCount(0);

  await page.getByRole("link", { name: "Домашнее задание" }).click();
  await expect(page).toHaveURL(/\/homework$/);
  await expect(page.getByRole("heading", { level: 1, name: "Мои задания" })).toBeVisible();
});

test("неверный ответ не раскрывает правильный ответ и разбор", async ({ page }) => {
  await loginStudent(page);
  await page.goto(LESSON_URL);

  const ex1 = page.getByRole("region", { name: "Задание 1" });
  await ex1.getByRole("radio", { name: "5" }).check();
  await ex1.getByRole("button", { name: "Проверить", exact: true }).click();

  await expect(ex1.getByText("Пока неверно.")).toBeVisible();
  const feedback = await ex1.locator(".ui-alert--error").innerText();
  expect(feedback).not.toContain("7");
  expect(feedback).not.toContain("Ответ");

  await expect(page.locator(".result-solution")).toHaveCount(0);
  await expect(page.getByRole("heading", { name: "Как решать" })).toHaveCount(0);
});

test("виджет мастерства и навигация по заданиям доступны с клавиатуры", async ({ page }) => {
  await loginStudent(page);
  await page.goto(LESSON_URL);

  await expect(page.getByRole("progressbar")).toBeVisible();
  await page.getByRole("button", { name: "Перейти к заданию 4" }).click();
  await expect(page.locator("#exercise-ex-04")).toBeFocused();
});
