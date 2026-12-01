import { readFileSync } from "node:fs";
import { fileURLToPath } from "node:url";
import { expect, test } from "@playwright/test";
import { LESSON_URL, loginStudent } from "./helpers";

/**
 * A11y-ворота S-08: 0 critical на плеере урока (все виджеты и подсказки).
 * axe-core инжектится из node_modules, проверяется содержимое `main`.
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

test("axe: плеер урока без critical-нарушений", async ({ page }) => {
  test.setTimeout(120_000);
  await loginStudent(page);
  await page.goto(LESSON_URL);
  await expect(
    page.getByRole("heading", { level: 1, name: "Счёт от 1 до 10. Сложение в пределах 10" }),
  ).toBeVisible();

  // Раскрываем подсказку и проверяем ответ, чтобы axe увидел живые состояния.
  const ex1 = page.getByRole("region", { name: "Задание 1" });
  await ex1.getByRole("button", { name: "Подсказка 1 из 1" }).click();
  await ex1.getByRole("radio", { name: "7" }).check();
  await ex1.getByRole("button", { name: "Проверить", exact: true }).click();
  await expect(ex1.getByText("Верно.")).toBeVisible();

  await page.addScriptTag({ content: axeScript });
  const results = (await page.evaluate(
    `axe.run({ include: [{ selector: 'main' }] }, { tags: ['wcag2a', 'wcag2aa'] })`,
  )) as { violations: AxeViolation[] };

  const critical = results.violations.filter((violation) => violation.impact === "critical");
  const serious = results.violations.filter((violation) => violation.impact === "serious");
  if (serious.length > 0) {
    console.warn(
      "axe /lesson: serious (не блокирует DoD):",
      JSON.stringify(serious.map((violation) => violation.id)),
    );
  }
  expect(
    critical.map((violation) => ({
      id: violation.id,
      nodes: violation.nodes.map((node) => node.target.join(" ")),
    })),
    "axe /lesson: critical",
  ).toEqual([]);
});
