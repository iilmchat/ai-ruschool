import { readFileSync } from "node:fs";
import { fileURLToPath } from "node:url";
import { expect, test, type Page } from "@playwright/test";
import { loginStudent, loginTeacher, submitManualWork } from "./helpers";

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

/** S-21b: AI-анализ в очереди ревью, флаги-сигналы, light/dark и 375 px. */
test("учитель: AI-анализ и флаги на 375px, axe light/dark", async ({ page }) => {
  test.setTimeout(240_000);
  await page.setViewportSize({ width: 375, height: 812 });
  await loginStudent(page);
  await submitManualWork(page);

  await page.getByRole("button", { name: "Выйти" }).click();
  await loginTeacher(page);
  await page.getByRole("link", { name: "Кабинет учителя" }).click();
  await page.getByRole("tab", { name: /Очередь ревью/ }).click();
  await expect(page.getByRole("heading", { level: 3, name: "Ученик: Маша" })).toBeVisible();

  await page.getByRole("button", { name: "Помочь проверить" }).click();
  await expect(page.getByRole("heading", { level: 4, name: "ИИ-анализ" })).toBeVisible();
  await expect(page.getByText("Уверенность ИИ: 62 %")).toBeVisible();
  await expect(page.getByText("Мало усилий")).toBeVisible();
  await expect(page.getByText("Возможное совпадение")).toBeVisible();
  await expect(page.getByText("Возможно, помогал ИИ")).toBeVisible();
  await expect(page.getByText("Не похоже на профиль")).toBeVisible();
  await expect(
    page.getByText("Сигнал, а не вердикт — решение за учителем"),
  ).toBeVisible();
  await expect(page.getByRole("button", { name: "Повторить анализ" })).toBeVisible();

  const metrics = await page.evaluate(() => ({
    scrollWidth: document.documentElement.scrollWidth,
    innerWidth: window.innerWidth,
  }));
  expect(metrics.scrollWidth).toBeLessThanOrEqual(metrics.innerWidth + 1);

  await scan(page, "/teacher (AI light)");
  await page.emulateMedia({ colorScheme: "dark" });
  await scan(page, "/teacher (AI dark)");

  // Ручной вердикт не блокируется AI и не подставляется им.
  await page.getByRole("button", { name: "Принять" }).click();
  await expect(page.getByText("Работа проверена.")).toBeVisible();

  // После ревью блок остаётся доступным в «Проверенных».
  await page.getByRole("button", { name: /Проверенные/ }).click();
  await expect(page.getByRole("heading", { level: 4, name: "ИИ-анализ" })).toBeVisible();
  await expect(page.getByRole("button", { name: "Помочь проверить" })).toBeVisible();
});
