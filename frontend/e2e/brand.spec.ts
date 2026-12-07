import { readFileSync } from "node:fs";
import { fileURLToPath } from "node:url";
import { expect, test, type Page } from "@playwright/test";
import { LESSON_URL, loginStudent } from "./helpers";

/**
 * S-17u: бренд-ассеты, M3-токены, тёмная тема и axe в dark/light.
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

test("бренд-ассеты доступны, шапка не ломается на мобильном", async ({ page, request }) => {
  for (const asset of [
    "/brand/logo-icon.svg",
    "/brand/favicon.svg",
    "/brand/favicon.ico",
    "/brand/apple-touch-icon.png",
  ]) {
    const response = await request.get(asset);
    expect(response.status(), asset).toBe(200);
  }

  await page.setViewportSize({ width: 320, height: 800 });
  await page.goto("/");
  const brand = page.getByRole("link", { name: "ai-ruschool" });
  await expect(brand).toBeVisible();
  const logo = brand.locator("img.brand__logo");
  await expect(logo).toHaveAttribute("src", "/brand/logo-icon.svg");
  await expect(logo).toHaveAttribute("alt", "");
  const box = await logo.boundingBox();
  expect(box?.width).toBe(28);
  expect(box?.height).toBe(28);
  const metrics = await page.evaluate(() => ({
    scrollWidth: document.documentElement.scrollWidth,
    innerWidth: window.innerWidth,
  }));
  expect(metrics.scrollWidth).toBeLessThanOrEqual(metrics.innerWidth + 1);
});

test("self-hosted шрифты: нет внешних запросов, Inter/Montserrat/Manrope загружаются", async ({
  page,
}) => {
  const requested: string[] = [];
  page.on("request", (request) => requested.push(request.url()));

  await page.goto("/");
  await page.evaluate(async () => {
    await Promise.all([
      document.fonts.load("400 16px Inter"),
      document.fonts.load("700 16px Montserrat"),
      document.fonts.load("500 16px Manrope"),
    ]);
    await document.fonts.ready;
  });

  const loaded = await page.evaluate(() => ({
    inter: document.fonts.check("400 16px Inter"),
    montserrat: document.fonts.check("700 16px Montserrat"),
    manrope: document.fonts.check("500 16px Manrope"),
  }));
  expect(loaded).toEqual({ inter: true, montserrat: true, manrope: true });

  expect(
    requested.filter((url) => /fonts\.(googleapis|gstatic)\.com/.test(url)),
  ).toEqual([]);
  const resources = await page.evaluate(() =>
    performance
      .getEntriesByType("resource")
      .map((entry) => entry.name)
      .filter((name) => name.includes("/brand/fonts/")),
  );
  expect(resources.length).toBeGreaterThan(0);

  const preloads = page.locator('link[rel="preload"][as="font"]');
  await expect(preloads).toHaveCount(2);
  await expect(preloads.first()).toHaveAttribute(
    "href",
    "/brand/fonts/inter-cyrillic-400.woff2",
  );
});

test.describe("тёмная тема", () => {
  test.use({ colorScheme: "dark" });

  test("токены переключаются media и data-theme", async ({ page }) => {
    await page.goto("/");
    const darkPrimary = await page.evaluate(() =>
      getComputedStyle(document.documentElement).getPropertyValue("--md-sys-color-primary").trim(),
    );
    expect(darkPrimary).toBe("#D0BCFF");

    await page.emulateMedia({ colorScheme: "light" });
    const lightPrimary = await page.evaluate(() =>
      getComputedStyle(document.documentElement).getPropertyValue("--md-sys-color-primary").trim(),
    );
    expect(lightPrimary).toBe("#6B38D4");

    await page.evaluate(() => {
      document.documentElement.dataset.theme = "dark";
    });
    const attrPrimary = await page.evaluate(() =>
      getComputedStyle(document.documentElement).getPropertyValue("--md-sys-color-primary").trim(),
    );
    expect(attrPrimary).toBe("#D0BCFF");
  });

  test("axe dark: публичные страницы, ученик, учитель и админ", async ({ page }) => {
    test.setTimeout(180_000);
    await page.goto("/");
    await scan(page, "dark /");
    await page.goto("/login");
    await scan(page, "dark /login");

    await loginStudent(page);
    await page.goto("/dashboard");
    await scan(page, "dark /dashboard");
    await page.goto("/homework");
    await scan(page, "dark /homework");
    await page.goto("/progress");
    await scan(page, "dark /progress");
    await page.goto(LESSON_URL);
    await scan(page, "dark /lesson");

    await page.getByRole("button", { name: "Выйти" }).click();
    await page.getByRole("link", { name: "Войти", exact: true }).click();
    await page.getByLabel("Электронная почта").fill("teacher@ruschool.dev");
    await page.getByLabel("Пароль").fill("teacher123");
    await page.getByRole("button", { name: "Войти", exact: true }).click();
    await expect(page.getByRole("heading", { level: 1, name: "Моя главная" })).toBeVisible();
    await page.goto("/teacher");
    await expect(page.getByRole("tab", { name: /Обзор/ })).toBeVisible();
    await scan(page, "dark /teacher (overview)");

    await page.getByRole("tab", { name: /Назначения/ }).click();
    await scan(page, "dark /teacher (assignments)");

    await page.getByRole("tab", { name: /Очередь ревью/ }).click();
    await scan(page, "dark /teacher (review)");

    await page.getByRole("button", { name: "Выйти" }).click();
    await page.getByRole("link", { name: "Войти", exact: true }).click();
    await page.getByLabel("Электронная почта").fill("admin@ruschool.dev");
    await page.getByLabel("Пароль").fill("admin123");
    await page.getByRole("button", { name: "Войти", exact: true }).click();
    await expect(page.getByRole("heading", { level: 1, name: "Моя главная" })).toBeVisible();
    await page.goto("/admin");
    await expect(page.getByRole("heading", { level: 1, name: "Админ-панель" })).toBeVisible();
    await scan(page, "dark /admin (users)");

    for (const tab of [/Классы/, /Провайдеры LLM/, /Квоты/, /Аудит/]) {
      await page.getByRole("tab", { name: tab }).click();
      await scan(page, `dark /admin (${String(tab)})`);
    }
  });
});
