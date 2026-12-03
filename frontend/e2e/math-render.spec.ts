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
  await expect(figures).toHaveCount(6);
  await expect(page.getByRole("img", { name: /Прямая y = 2x \+ 1/ })).toBeVisible();
  await expect(page.getByRole("img", { name: /Прямоугольный треугольник ABC/ })).toBeVisible();
  await expect(page.getByRole("img", { name: /Прямой угол AOB/ })).toBeVisible();
  await expect(page.getByRole("img", { name: /Четырёхугольник ABCD/ })).toBeVisible();
  await expect(page.getByRole("img", { name: /Окружность с центром O/ })).toBeVisible();
  await expect(page.getByRole("img", { name: /Столбчатая диаграмма/ })).toBeVisible();

  const triangle = page.getByRole("img", { name: /Прямоугольный треугольник ABC/ });
  await expect(triangle.locator(".figure-mark--right-angle")).toHaveCount(1);
  await expect(triangle.locator(".figure-mark--equal .figure-mark-stroke")).toHaveCount(2);
  await expect(triangle.locator(".figure-mark[aria-hidden='true']").first()).toBeAttached();

  const angle = page.getByRole("img", { name: /Прямой угол AOB/ });
  await expect(angle.locator(".figure-mark--right-angle")).toHaveCount(1);

  const polygon = page.getByRole("img", { name: /Четырёхугольник ABCD/ });
  await expect(polygon.locator("polygon.figure-shape")).toBeAttached();
  await expect(polygon.locator(".figure-mark--right-angle")).toHaveCount(1);
  await expect(polygon.locator(".figure-mark--equal .figure-mark-stroke")).toHaveCount(2);

  const circle = page.getByRole("img", { name: /Окружность с центром O/ });
  await expect(circle.locator("circle.figure-shape")).toBeAttached();
  await expect(circle.locator("line.figure-radius")).toBeAttached();
  await expect(circle.locator("path.figure-arc")).toBeAttached();
  await expect(circle.locator(".figure-point")).toHaveCount(3);
  const circleLabels = circle.locator("text.figure-text");
  await expect(circleLabels).toHaveCount(3);
  await expect(circleLabels.nth(0)).toHaveText("O");
  await expect(circleLabels.nth(1)).toHaveText("A");
  await expect(circleLabels.nth(2)).toHaveText("B");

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
