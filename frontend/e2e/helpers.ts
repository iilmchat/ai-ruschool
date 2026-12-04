import type { Page } from "@playwright/test";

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

/** Минимальный PNG 1×1 для проверки выбора ручной работы. */
export const PNG_1X1 = Buffer.from(
  "iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAQAAAC1HAwCAAAAC0lEQVR42mP8/x8AAwMCAO+ip1sAAAAASUVORK5CYII=",
  "base64",
);
