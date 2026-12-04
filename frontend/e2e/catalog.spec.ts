import { readFileSync } from "node:fs";
import { fileURLToPath } from "node:url";
import { expect, test, type Page } from "@playwright/test";
import { loginStudent } from "./helpers";

interface AxeViolation {
  id: string;
  impact: string | null;
  nodes: Array<{ target: string[] }>;
}

const axeScript = readFileSync(
  fileURLToPath(new URL("../node_modules/axe-core/axe.min.js", import.meta.url)),
  "utf-8",
);

async function scan(page: Page, route: string): Promise<void> {
  await expect(page.locator("main#main")).toBeVisible();
  // Стабилизировать цвета перед axe: без transition/animation (иначе axe ловит
  // промежуточные значения при смене темы и даёт ложный color-contrast).
  await page.addStyleTag({
    content:
      "*,*::before,*::after{transition:none!important;animation:none!important}",
  });
  await page.evaluate(
    () => new Promise((resolve) => requestAnimationFrame(() =>
      requestAnimationFrame(() => resolve(null)),
    )),
  );
  await page.addScriptTag({ content: axeScript });
  const results = (await page.evaluate(
    `axe.run(document, { tags: ['wcag2a', 'wcag2aa'] })`,
  )) as { violations: AxeViolation[] };
  const blocking = results.violations.filter(
    (violation) => violation.impact === "critical" || violation.impact === "serious",
  );
  if (blocking.length > 0) {
    console.error(
      `axe ${route}: ${blocking.length} blocking`,
      JSON.stringify(
        blocking.map((violation) => ({
          id: violation.id,
          impact: violation.impact,
          nodes: violation.nodes.map((node) => node.target.join(" ")),
        })),
      ),
    );
  }
  expect(
    blocking.map((violation) => ({ id: violation.id, impact: violation.impact })),
    `axe ${route}: critical/serious`,
  ).toEqual([]);
}

/** S-22c: фильтр уровней, счётчики, advanced-курс, 375 px и axe. */
test("каталог: фильтр уровня, advanced-курс, 375px, axe light/dark", async ({ page }) => {
  test.setTimeout(180_000);
  await page.setViewportSize({ width: 375, height: 812 });
  await loginStudent(page);
  await page.locator(".dashboard-header").getByRole("link", { name: "Каталог" }).click();
  await expect(page).toHaveURL(/\/catalog$/);

  await expect(page.getByRole("heading", { level: 1, name: "Каталог курсов" })).toBeVisible();
  await expect(page.getByRole("button", { name: "Все 30" })).toBeVisible();
  await expect(page.getByRole("button", { name: "Базовый 29" })).toBeVisible();
  await expect(page.getByRole("button", { name: "Углублённый 1" })).toBeVisible();
  await expect(page.locator(".course-card")).toHaveCount(30);

  await page.getByRole("button", { name: "Углублённый 1" }).click();
  await expect(page.locator(".course-card")).toHaveCount(1);
  await expect(page.getByRole("button", { name: "Углублённый 1" })).toHaveAttribute(
    "aria-pressed",
    "true",
  );
  await expect(page.getByText("углублённый", { exact: true })).toBeVisible();

  const catalogOverflow = await page.evaluate(() => ({
    scrollWidth: document.documentElement.scrollWidth,
    innerWidth: window.innerWidth,
  }));
  expect(catalogOverflow.scrollWidth).toBeLessThanOrEqual(catalogOverflow.innerWidth + 1);
  await scan(page, "catalog advanced light");

  await page
    .getByRole("link", { name: /Математика, 7 класс \(углублённый\)/ })
    .click();
  await expect(page).toHaveURL(/\/courses\/course-math-7-advanced$/);
  await expect(
    page.getByRole("heading", { level: 1, name: "Математика, 7 класс (углублённый)" }),
  ).toBeVisible();
  await expect(page.locator(".course-header__title .ui-status")).toHaveText("углублённый");
  await expect(page.locator(".course-lesson")).toHaveCount(5);
  await expect(page.getByRole("heading", { level: 2, name: "Основы доказательств" })).toBeVisible();

  const courseOverflow = await page.evaluate(() => ({
    scrollWidth: document.documentElement.scrollWidth,
    innerWidth: window.innerWidth,
  }));
  expect(courseOverflow.scrollWidth).toBeLessThanOrEqual(courseOverflow.innerWidth + 1);
  await scan(page, "course advanced light");

  await page.emulateMedia({ colorScheme: "dark" });
  await scan(page, "course advanced dark");

  await page.getByRole("link", { name: /Назад в каталог/ }).click();
  await expect(page).toHaveURL(/\/catalog\?level=advanced$/);
  await expect(page.locator(".course-card")).toHaveCount(1);
  await expect(page.getByRole("button", { name: "Углублённый 1" })).toHaveAttribute(
    "aria-pressed",
    "true",
  );
});
