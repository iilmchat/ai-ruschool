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
  const firstAssignment = page.locator(".assignment-item").first();
  await expect(
    firstAssignment.getByRole("heading", {
      level: 2,
      name: "Счёт от 1 до 10. Сложение в пределах 10",
    }),
  ).toBeVisible();
  await expect(firstAssignment.getByText("Домашняя работа")).toBeVisible();
  await expect(firstAssignment.getByText("Не начато")).toBeVisible();

  await firstAssignment.getByRole("link", { name: "Открыть урок" }).click();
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

  await page.getByRole("tab", { name: /Очередь ревью/ }).click();
  await expect(page.getByRole("button", { name: /Ждут проверки/ })).toBeVisible();
  await expect(page.getByRole("heading", { level: 3, name: "Ученик: Маша" })).toBeVisible();
  await expect(page.getByAltText("Работа ученика Маша")).toBeVisible();

  await page.getByLabel("Комментарий").fill("Аккуратная работа!");
  await page.getByRole("button", { name: "Принять" }).click();
  await expect(page.getByText("Работа проверена.")).toBeVisible();
  await expect(page.getByText("Всё проверено — новых работ нет.")).toBeVisible();

  await page.getByRole("button", { name: /Проверенные/ }).click();
  await expect(page.getByText("Принято")).toBeVisible();
});

test("учитель создаёт назначение класса", async ({ page }) => {
  await page.goto("/login");
  await page.getByLabel("Электронная почта").fill("teacher@ruschool.dev");
  await page.getByLabel("Пароль").fill("teacher123");
  await page.getByRole("button", { name: "Войти", exact: true }).click();
  await page.getByRole("link", { name: "Кабинет учителя" }).click();

  // Обзор: метрики, бейджи, поиск и сортировка.
  await expect(page.getByRole("tab", { name: /Обзор/ })).toHaveAttribute("aria-selected", "true");
  await expect(page.getByRole("heading", { level: 3, name: "Требуют внимания" })).toBeVisible();
  await page.getByLabel("Поиск по имени").fill("Маша");
  await expect(page.locator("tbody tr")).toHaveCount(1);
  await expect(page.locator("tbody tr")).toContainText("Маша");
  await page.getByLabel("Поиск по имени").fill("");
  await page.getByLabel("Сортировать").selectOption("mastery");
  await page.getByRole("button", { name: "По возрастанию" }).click();
  await expect(page.getByRole("button", { name: "По убыванию" })).toBeVisible();

  await page.getByRole("tab", { name: /Назначения/ }).click();
  await page.getByText("Создать назначение").click();
  await page.getByRole("radio", { name: "Классная работа" }).check();
  await page.getByRole("button", { name: "Назначить урок" }).click();

  await expect(page.getByText("Назначение создано.")).toBeVisible();
  const highlighted = page.locator("tr[data-highlighted='true']");
  await expect(highlighted).toBeVisible();
  await expect(highlighted).toContainText("Счёт от 1 до 10");
  await expect(highlighted).toContainText("Активное");
});
