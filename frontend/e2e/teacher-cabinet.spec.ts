import { expect, test } from "@playwright/test";
import { PNG_1X1, loginStudent } from "./helpers";

/**
 * Сквозной путь S-09 (мок-API): ученик видит назначение, проходит homework,
 * загружает фото; учитель видит очередь и принимает работу.
 */
test("ученик сдаёт работу, учитель принимает её из очереди", async ({ page }) => {
  await loginStudent(page);
  await page.getByRole("link", { name: "Мои задания" }).click();

  await expect(page.getByRole("heading", { level: 1, name: "Мои задания" })).toBeVisible();
  await expect(
    page.getByRole("heading", {
      level: 2,
      name: "Счёт от 1 до 10. Сложение в пределах 10",
    }),
  ).toBeVisible();
  await expect(page.getByText("Домашняя работа")).toBeVisible();
  await expect(page.getByText("Не начато")).toBeVisible();

  await page.getByRole("link", { name: "Открыть урок" }).click();
  await expect(page).toHaveURL(/\/lesson\/math-g1-u1-l01\?assignmentId=/);
  await expect(page.getByRole("heading", { level: 1 })).toContainText("Счёт от 1 до 10");

  // Homework: hw-01 numeric, hw-02 single, hw-03 numeric, hw-04 manual.
  const task1 = page.getByRole("region", { name: "Задание 1" });
  await task1.getByLabel("Твой ответ").fill("6");
  await task1.getByRole("button", { name: "Проверить", exact: true }).click();
  await expect(task1.getByText("Баллы: 1 из 1")).toBeVisible();

  const task2 = page.getByRole("region", { name: "Задание 2" });
  await task2.getByRole("radio", { name: "8" }).check();
  await task2.getByRole("button", { name: "Проверить", exact: true }).click();
  await expect(task2.getByText("Баллы: 1 из 1")).toBeVisible();

  const task3 = page.getByRole("region", { name: "Задание 3" });
  await task3.getByLabel("Твой ответ").fill("5");
  await task3.getByRole("button", { name: "Проверить", exact: true }).click();
  await expect(task3.getByText("Баллы: 2 из 2")).toBeVisible();

  const task4 = page.getByRole("region", { name: "Задание 4" });
  await task4.locator('input[type="file"]').setInputFiles({
    name: "work.png",
    mimeType: "image/png",
    buffer: PNG_1X1,
  });
  await expect(task4.getByAltText("Предпросмотр работы")).toBeVisible();
  await task4.getByRole("button", { name: "Проверить", exact: true }).click();
  await expect(task4.getByText("На проверке.")).toBeVisible();

  await page.getByRole("button", { name: "Завершить урок" }).click();
  await expect(page.getByRole("heading", { level: 1, name: "Результат урока" })).toBeVisible();
  await expect(page.getByText("4 из 7")).toBeVisible();

  // Учитель входит в том же браузере: мок-хранилище сохраняет загрузку.
  await page.getByRole("button", { name: "Выйти" }).click();
  await page.getByRole("link", { name: "Войти", exact: true }).click();
  await page.getByLabel("Электронная почта").fill("teacher@ruschool.dev");
  await page.getByLabel("Пароль").fill("teacher123");
  await page.getByRole("button", { name: "Войти", exact: true }).click();
  await page.getByRole("link", { name: "Кабинет учителя" }).click();

  await expect(page.getByRole("heading", { level: 2, name: "Очередь проверки" })).toBeVisible();
  const card = page.locator(".review-card", { hasText: "Маша" });
  await expect(card).toBeVisible();
  await expect(card.getByAltText("Работа ученика Маша")).toBeVisible();
  await card.getByLabel("Комментарий").fill("Аккуратная работа!");

  await card.getByRole("button", { name: "Принять" }).click();
  await expect(page.getByText("Работа проверена.")).toBeVisible();
  await expect(page.getByText("Очередь пуста — все работы проверены.")).toBeVisible();
});

test("учитель создаёт назначение класса", async ({ page }) => {
  await page.goto("/login");
  await page.getByLabel("Электронная почта").fill("teacher@ruschool.dev");
  await page.getByLabel("Пароль").fill("teacher123");
  await page.getByRole("button", { name: "Войти", exact: true }).click();
  await page.getByRole("link", { name: "Кабинет учителя" }).click();

  await expect(page.getByRole("heading", { level: 2, name: "Новое назначение" })).toBeVisible();
  await page.getByRole("radio", { name: "Классная работа" }).check();
  await page.getByRole("button", { name: "Назначить урок" }).click();

  await expect(page.getByText("Назначение создано.")).toBeVisible();
  await expect(page.getByRole("heading", { level: 2, name: "Назначения класса" })).toBeVisible();
});
