import { expect, test } from "@playwright/test";
import { LESSON_URL, loginStudent } from "./helpers";

/**
 * S-12b: KaTeX и SVG-фигуры в плеере. Проверяем inline/display-формулы,
 * доступные title/desc у фигур и что клавиатурный сценарий не сломан.
 */
test("урок с формулами и фигурами: KaTeX, SVG и клавиатура", async ({ page }) => {
  await loginStudent(page);
  await page.goto(LESSON_URL);
  await expect(page.getByRole("heading", { level: 1 })).toContainText("Счёт от 1 до 10");

  await expect(page.locator(".katex").first()).toBeVisible();
  await expect(page.locator(".katex-display").first()).toBeVisible();
  await expect(page.locator(".katex-mathml math").first()).toBeAttached();

  const figures = page.locator("svg.figure-svg");
  await expect(figures).toHaveCount(3);
  await expect(page.getByRole("img", { name: /Прямая y = 2x \+ 1/ })).toBeVisible();
  await expect(page.getByRole("img", { name: /треугольник ABC/ })).toBeVisible();
  await expect(page.getByRole("img", { name: /Столбчатая диаграмма/ })).toBeVisible();

  const figureTitles = await page
    .locator("svg.figure-svg")
    .evaluateAll((nodes) => nodes.map((node) => node.querySelector("title")?.textContent ?? ""));
  expect(figureTitles.every((title) => title.trim().length > 0)).toBe(true);

  // Формулы в prompt/options и клавиатурный фокус на заданиях.
  const ex1 = page.getByRole("region", { name: "Задание 1" });
  await expect(ex1.locator(".katex").first()).toBeVisible();
  await page.getByRole("button", { name: "Перейти к заданию 3" }).focus();
  await page.keyboard.press("Enter");
  await expect(page.locator("#exercise-ex-03")).toBeFocused();
});
