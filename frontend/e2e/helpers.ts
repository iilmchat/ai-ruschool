import { expect, type Page } from "@playwright/test";

/** Демо-урок из контента S-10, который отдаёт мок GET /lessons/{id}. */
export const LESSON_URL = "/lesson/math-g1-u1-l01";

/** Вход ученика по инвайт-коду через UI (мок-API S-07). */
export async function loginStudent(page: Page): Promise<void> {
  await page.goto("/join");
  await page.getByLabel("Код класса").fill("MAT-1A");
  await page.getByLabel("Логин").fill("masha");
  await page.getByLabel("Пароль").fill("masha123");
  await page.getByRole("button", { name: "Войти в класс" }).click();
  await page.waitForURL(/\/dashboard$/);
}

/** Вход администратора (мок-фикстуры S-19b). */
export async function loginAdmin(page: Page): Promise<void> {
  await page.goto("/login");
  await page.getByLabel("Электронная почта").fill("admin@ruschool.dev");
  await page.getByLabel("Пароль").fill("admin123");
  await page.getByRole("button", { name: "Войти", exact: true }).click();
  await page.waitForURL(/\/dashboard$/);
}

/** Вход учителя (после выхода из сессии ученика/админа). */
export async function loginTeacher(page: Page): Promise<void> {
  await page.getByRole("link", { name: "Войти", exact: true }).click();
  await page.getByLabel("Электронная почта").fill("teacher@ruschool.dev");
  await page.getByLabel("Пароль").fill("teacher123");
  await page.getByRole("button", { name: "Войти", exact: true }).click();
  await page.waitForURL(/\/dashboard$/);
}

/** Ученик открывает первое назначение и загружает ручную работу (S-21b e2e). */
export async function submitManualWork(page: Page): Promise<void> {
  await page.goto("/homework");
  const firstAssignment = page.locator(".assignment-item").first();
  await firstAssignment.getByRole("link", { name: "Открыть урок" }).click();
  const task4 = page.getByRole("region", { name: "Задание 4" });
  await task4.locator('input[type="file"]').setInputFiles({
    name: "work.png",
    mimeType: "image/png",
    buffer: PNG_1X1,
  });
  await task4.getByRole("button", { name: "Проверить", exact: true }).click();
  await expect(task4.getByText("На проверке.")).toBeVisible();
}

/** Минимальный PNG 1×1 для проверки выбора ручной работы. */
export const PNG_1X1 = Buffer.from(
  "iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAQAAAC1HAwCAAAAC0lEQVR42mP8/x8AAwMCAO+ip1sAAAAASUVORK5CYII=",
  "base64",
);
