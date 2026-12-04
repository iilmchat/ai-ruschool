import { readFileSync } from "node:fs";
import { fileURLToPath } from "node:url";
import { expect, test, type Page } from "@playwright/test";
import { LESSON_URL, loginAdmin, loginStudent } from "./helpers";

/**
 * A11y-ворота S-11a: axe на всех маршрутах (гость/ученик/учитель),
 * 0 critical и 0 serious. Проверяется вся страница (шапка, main, футер).
 */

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

test("axe: публичные маршруты и 404", async ({ page }) => {
  test.setTimeout(180_000);
  for (const route of ["/", "/login", "/join", "/register", "/no-such-page"]) {
    await page.goto(route);
    await scan(page, route);
  }
});

test("axe: ученик — dashboard, задания, урок с вердиктом и подсказкой", async ({ page }) => {
  test.setTimeout(180_000);
  await loginStudent(page);

  await page.goto("/dashboard");
  await expect(page.getByRole("heading", { level: 1, name: "Моя главная" })).toBeVisible();
  await scan(page, "/dashboard");

  await page.goto("/homework");
  await expect(page.getByRole("heading", { level: 1, name: "Мои задания" })).toBeVisible();
  await scan(page, "/homework");

  await page.goto("/progress");
  await expect(page.getByRole("heading", { level: 1, name: "Мой прогресс" })).toBeVisible();
  await scan(page, "/progress");

  await page.goto(LESSON_URL);
  await expect(page.getByRole("heading", { level: 1 })).toContainText("Счёт от 1 до 10");
  const ex1 = page.getByRole("region", { name: "Задание 1" });
  await ex1.getByRole("button", { name: "Подсказка 1 из 1" }).click();
  await ex1.getByRole("radio", { name: "7" }).check();
  await ex1.getByRole("button", { name: "Проверить", exact: true }).click();
  await expect(ex1.getByText("Верно.")).toBeVisible();
  await scan(page, "/lesson/:id");
});

test("axe: учитель — кабинет с дашбордом и очередью", async ({ page }) => {
  test.setTimeout(180_000);
  await page.goto("/login");
  await page.getByLabel("Электронная почта").fill("teacher@ruschool.dev");
  await page.getByLabel("Пароль").fill("teacher123");
  await page.getByRole("button", { name: "Войти", exact: true }).click();
  await expect(page.getByRole("heading", { level: 1, name: "Моя главная" })).toBeVisible();

  await page.goto("/teacher");
  await expect(page.getByRole("tab", { name: /Обзор/ })).toBeVisible();
  await scan(page, "/teacher (overview)");

  await page.getByRole("tab", { name: /Назначения/ }).click();
  await scan(page, "/teacher (assignments)");

  await page.getByRole("tab", { name: /Очередь ревью/ }).click();
  await scan(page, "/teacher (review)");
});

test("axe: админ — все пять табов", async ({ page }) => {
  test.setTimeout(180_000);
  await loginAdmin(page);
  await page.goto("/admin");
  await expect(page.getByRole("heading", { level: 1, name: "Админ-панель" })).toBeVisible();

  await scan(page, "/admin (users)");
  for (const tab of [/Классы/, /Провайдеры LLM/, /Квоты/, /Аудит/]) {
    await page.getByRole("tab", { name: tab }).click();
    await scan(page, `/admin (${String(tab)})`);
  }
});
