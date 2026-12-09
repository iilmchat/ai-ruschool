import { expect, test } from "@playwright/test";
import { loginAdmin } from "./helpers";

/** S-19b: админка — табы, self-protection, провайдеры, квоты и аудит. */
test("админ: пять табов, self-protection, провайдер с маской и аудит", async ({ page }) => {
  await page.setViewportSize({ width: 1280, height: 900 });
  await loginAdmin(page);

  await expect(page.getByRole("link", { name: "Админка" })).toBeVisible();
  await page.getByRole("link", { name: "Админка" }).click();
  await expect(page).toHaveURL(/\/admin$/);
  await expect(page.getByRole("heading", { level: 1, name: "Админ-панель" })).toBeVisible();
  await expect(page.getByRole("tab")).toHaveCount(5);

  const adminRow = page.getByRole("row", { name: /Администратор/ });
  await expect(
    adminRow.getByText("Свою учётную запись менять нельзя (self_protection)."),
  ).toBeVisible();
  await expect(adminRow.getByRole("button", { name: "Отключить" })).toBeDisabled();

  await page.getByRole("tab", { name: /Классы/ }).click();
  await expect(page.getByRole("rowheader", { name: "1 «А»" })).toBeVisible();

  await page.getByRole("tab", { name: /Провайдеры ИИ/ }).click();
  await expect(page.getByText("sk-***1234")).toBeVisible();
  await expect(page.locator("body")).not.toContainText("sk-demo-openai-1234");

  await page.getByRole("button", { name: "Добавить провайдера" }).click();
  const dialog = page.getByRole("dialog", { name: "Новый провайдер" });
  await dialog.getByLabel("Название").fill("E2E Local");
  await dialog.getByLabel("Базовый адрес").fill("http://localhost:1234/v1");
  await dialog.getByLabel("Модель").fill("e2e-model");
  await dialog.getByLabel(/API-ключ/).fill("sk-e2e-secret-7777");
  await dialog.getByRole("button", { name: "Сохранить" }).click();

  await expect(page.getByText("E2E Local")).toBeVisible();
  await expect(page.getByText("sk-***7777")).toBeVisible();
  await expect(page.locator("body")).not.toContainText("sk-e2e-secret-7777");

  await page.getByRole("tab", { name: /Квоты/ }).click();
  await expect(
    page.getByRole("progressbar", { name: /Использование бюджета: OpenAI GPT-4o mini/ }),
  ).toBeVisible();
  await expect(page.getByText("Квота превышена")).toBeVisible();

  await page.getByRole("tab", { name: /Аудит/ }).click();
  await page.getByLabel("Действие").selectOption("admin.provider.created");
  await page.getByRole("button", { name: "Применить" }).click();
  await expect(page.getByRole("cell", { name: "admin.provider.created" }).first()).toBeVisible();
  await expect(page.getByText(/Показано 1–/)).toBeVisible();
});

test("админ: 360–420px без горизонтального скролла во всех табах", async ({ page }) => {
  await page.setViewportSize({ width: 360, height: 800 });
  await loginAdmin(page);
  await page.goto("/admin");

  for (const width of [360, 375, 420]) {
    await page.setViewportSize({ width, height: 800 });
    for (const tab of [/Пользователи/, /Классы/, /Провайдеры ИИ/, /Квоты/, /Аудит/]) {
      await page.getByRole("tab", { name: tab }).click();
      const metrics = await page.evaluate(() => ({
        scrollWidth: document.documentElement.scrollWidth,
        innerWidth: window.innerWidth,
      }));
      expect(metrics.scrollWidth, `${width} ${String(tab)}`).toBeLessThanOrEqual(
        metrics.innerWidth + 1,
      );
    }
  }
});

test("не-админ не видит пункт и редиректится с /admin", async ({ page }) => {
  await page.goto("/login");
  await page.getByLabel("Электронная почта").fill("teacher@ruschool.dev");
  await page.getByLabel("Пароль").fill("teacher123");
  await page.getByRole("button", { name: "Войти", exact: true }).click();
  await page.waitForURL(/\/dashboard$/);

  await expect(page.getByRole("link", { name: "Админка" })).toHaveCount(0);
  await page.goto("/admin");
  await expect(page).toHaveURL(/\/dashboard$/);
});
