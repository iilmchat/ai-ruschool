import { expect, test } from "@playwright/test";
import { loginStudent } from "./helpers";

/**
 * S-17s: ученик на мобильном — dashboard → урок по «Продолжить» →
 * задания → прогресс, нижняя навигация и фильтры.
 */
test("ученик: continue, bottom-nav, задания и прогресс на 375px", async ({ page }) => {
  await page.setViewportSize({ width: 375, height: 812 });
  await loginStudent(page);

  const bottomNav = page.getByRole("navigation", { name: "Мобильная навигация" });
  await expect(bottomNav).toBeVisible();
  await expect(bottomNav.getByRole("link", { name: /Главная/ })).toHaveAttribute(
    "aria-current",
    "page",
  );

  await page.getByRole("link", { name: "Продолжить" }).click();
  await expect(page).toHaveURL(/\/lesson\/math-g1-u1-l01$/);
  await expect(page.getByRole("heading", { level: 1 })).toContainText("Счёт от 1 до 10");

  await bottomNav.getByRole("link", { name: /Мои задания/ }).click();
  await expect(page.getByRole("heading", { level: 1, name: "Мои задания" })).toBeVisible();

  await bottomNav.getByRole("link", { name: /Прогресс/ }).click();
  await expect(page).toHaveURL(/\/progress$/);
  await expect(page.getByRole("heading", { level: 1, name: "Мой прогресс" })).toBeVisible();
  await expect(bottomNav.getByRole("link", { name: /Прогресс/ })).toHaveAttribute(
    "aria-current",
    "page",
  );

  await expect(page.getByText("Среднее освоение")).toBeVisible();
  await expect(page.locator(".progress-item")).toHaveCount(3);

  await page.getByRole("button", { name: "Русский" }).click();
  await expect(page.locator(".progress-item")).toHaveCount(1);
  await expect(page.getByText("Звуки и буквы")).toBeVisible();

  await page.getByRole("button", { name: "Литература" }).click();
  await expect(page.locator(".progress-item")).toHaveCount(1);
  await expect(page.getByText("Литература: сказки и рассказы")).toBeVisible();

  const metrics = await page.evaluate(() => ({
    scrollWidth: document.documentElement.scrollWidth,
    innerWidth: window.innerWidth,
  }));
  expect(metrics.scrollWidth).toBeLessThanOrEqual(metrics.innerWidth + 1);
});

test("дашборд и прогресс без горизонтального скролла на 360px", async ({ page }) => {
  await page.setViewportSize({ width: 360, height: 800 });
  await loginStudent(page);
  for (const route of ["/dashboard", "/homework", "/progress"]) {
    await page.goto(route);
    const metrics = await page.evaluate(() => ({
      scrollWidth: document.documentElement.scrollWidth,
      innerWidth: window.innerWidth,
    }));
    expect(metrics.scrollWidth, route).toBeLessThanOrEqual(metrics.innerWidth + 1);
  }
});

test("нижняя навигация скрыта на desktop", async ({ page }) => {
  await page.setViewportSize({ width: 1024, height: 800 });
  await loginStudent(page);
  await expect(page.getByRole("navigation", { name: "Мобильная навигация" })).toBeHidden();
});
