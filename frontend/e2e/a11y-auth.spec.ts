import { readFileSync } from "node:fs";
import { fileURLToPath } from "node:url";
import { expect, test, type Page } from "@playwright/test";

/**
 * A11y-ворота S-07 (DoD: 0 critical на auth-экранах).
 * axe-core читается из node_modules и инжектится в страницу (без CDN,
 * bypassCSP — dev-сервер не отдаёт CSP). Проверяется содержимое `main`.
 */

interface AxeViolation {
  id: string;
  impact: string | null;
  description: string;
  nodes: Array<{ target: string[] }>;
}

const axeScript = readFileSync(
  fileURLToPath(new URL("../node_modules/axe-core/axe.min.js", import.meta.url)),
  "utf-8",
);

const AUTH_ROUTES = ["/login", "/join", "/register"] as const;

async function runAxe(page: Page, route: string): Promise<AxeViolation[]> {
  await page.goto(route);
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
  return critical;
}

test("axe: auth-экраны без critical-нарушений", async ({ page }) => {
  test.setTimeout(120_000);
  for (const route of AUTH_ROUTES) {
    const critical = await runAxe(page, route);
    expect(
      critical.map((violation) => ({
        id: violation.id,
        nodes: violation.nodes.map((node) => node.target.join(" ")),
      })),
      `axe ${route}: critical`,
    ).toEqual([]);
  }
});
