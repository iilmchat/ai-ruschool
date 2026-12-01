import { readFileSync } from "node:fs";
import { fileURLToPath } from "node:url";
import { expect, test, type Page } from "@playwright/test";
import { loginStudent } from "./helpers";

/**
 * A11y-ворота S-09: новые страницы «Мои задания» и кабинет учителя.
 * axe-core инжектится из node_modules, проверяется `main`; DoD — 0 critical.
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

async function runAxe(page: Page, route: string): Promise<void> {
  await expect(page.locator("main#main")).toBeVisible();
  await page.addScriptTag({ content: axeScript });
  const results = (await page.evaluate(
    `axe.run({ include: [{ selector: 'main' }] }, { tags: ['wcag2a', 'wcag2aa'] })`,
  )) as { violations: AxeViolation[] };

  const critical = results.violations.filter((violation) => violation.impact === "critical");
  const serious = results.violations.filter((violation) => violation.impact === "serious");
  if (serious.length > 0) {
    console.warn(
      `axe ${route}: serious (не блокирует DoD):`,
      JSON.stringify(serious.map((violation) => violation.id)),
    );
  }
  expect(
    critical.map((violation) => ({
      id: violation.id,
      nodes: violation.nodes.map((node) => node.target.join(" ")),
    })),
    `axe ${route}: critical`,
  ).toEqual([]);
}

test("axe: задания ученика и кабинет учителя без critical", async ({ page }) => {
  test.setTimeout(120_000);

  await loginStudent(page);
  await page.goto("/homework");
  await expect(page.getByRole("heading", { level: 1, name: "Мои задания" })).toBeVisible();
  await runAxe(page, "/homework");

  await page.getByRole("button", { name: "Выйти" }).click();
  await page.getByRole("link", { name: "Войти", exact: true }).click();
  await page.getByLabel("Электронная почта").fill("teacher@ruschool.dev");
  await page.getByLabel("Пароль").fill("teacher123");
  await page.getByRole("button", { name: "Войти", exact: true }).click();
  await expect(page.getByRole("heading", { level: 1, name: "Моя главная" })).toBeVisible();

  await page.goto("/teacher");
  await expect(page.getByRole("heading", { level: 2, name: "Дашборд класса" })).toBeVisible();
  await runAxe(page, "/teacher");
});
