import { expect, test, type Page } from "@playwright/test";
import { LESSON_URL, loginStudent } from "./helpers";

/** Мобильная проверка S-11a: 320–768px, тач-цели, 200 % текста, sticky. */

async function expectNoPageOverflow(page: Page): Promise<void> {
  const metrics = await page.evaluate(() => ({
    scrollWidth: document.documentElement.scrollWidth,
    innerWidth: window.innerWidth,
  }));
  if (metrics.scrollWidth > metrics.innerWidth + 1) {
    const offenders = await page.evaluate(() =>
      Array.from(document.querySelectorAll<HTMLElement>("body *"))
        .filter((node) => node.getBoundingClientRect().right > window.innerWidth + 1)
        .slice(0, 12)
        .map(
          (node) =>
            `${node.tagName}.${node.className} right=${Math.round(node.getBoundingClientRect().right)}`,
        ),
    );
    console.error("overflow offenders:", offenders);
  }
  expect(metrics.scrollWidth, "горизонтальный скролл страницы").toBeLessThanOrEqual(
    metrics.innerWidth + 1,
  );
}

async function expectTouchTargets(page: Page): Promise<void> {
  const small = await page.evaluate(() => {
    const nodes = Array.from(
      document.querySelectorAll<HTMLElement>(
        "main a[href], main button, main select, main textarea, main input:not([type=radio]):not([type=checkbox])",
      ),
    );
    return nodes
      .filter((node) => {
        const rect = node.getBoundingClientRect();
        return rect.width > 0 && rect.height > 0 && rect.height < 44;
      })
      .map((node) => `${node.tagName}:${node.textContent?.trim().slice(0, 40)}`);
  });
  expect(small, "тач-цели меньше 44px").toEqual([]);
}

test.describe("мобильный ученик", () => {
  test.use({ viewport: { width: 320, height: 800 } });

  test("задания и урок без горизонтального скролла, тач-цели ≥44px", async ({ page }) => {
    await loginStudent(page);
    await page.goto("/homework");
    await expect(page.getByRole("heading", { level: 1, name: "Мои задания" })).toBeVisible();
    await expectNoPageOverflow(page);
    await expectTouchTargets(page);

    await page.goto(LESSON_URL);
    await expect(page.getByRole("heading", { level: 1 })).toContainText("Счёт от 1 до 10");
    await expectNoPageOverflow(page);
    await expectTouchTargets(page);
  });
});

test.describe("мобильный учитель", () => {
  test.use({ viewport: { width: 375, height: 812 } });

  test("кабинет: таблица в скролл-регионе, формы не вылезают", async ({ page }) => {
    await page.goto("/login");
    await page.getByLabel("Электронная почта").fill("teacher@ruschool.dev");
    await page.getByLabel("Пароль").fill("teacher123");
    await page.getByRole("button", { name: "Войти", exact: true }).click();
    await expect(page.getByRole("heading", { level: 1, name: "Моя главная" })).toBeVisible();

    await page.goto("/teacher");
    await expect(page.getByRole("tab", { name: /Обзор/ })).toBeVisible();
    await expectNoPageOverflow(page);
    await expectTouchTargets(page);

    await expect(page.locator(".student-cards")).toBeVisible();
    await expect(page.locator(".teacher-table-wrap--desktop")).toBeHidden();

    await page.getByRole("tab", { name: /Назначения/ }).click();
    await expect(page.getByText("Создать назначение")).toBeVisible();
    await page.getByText("Создать назначение").click();
    await expect(page.getByRole("button", { name: "Назначить урок" })).toBeVisible();
    await expectNoPageOverflow(page);

    await page.getByRole("tab", { name: /Очередь ревью/ }).click();
    await expect(page.getByRole("button", { name: /Ждут проверки/ })).toBeVisible();
    await expectNoPageOverflow(page);
    await expectTouchTargets(page);
  });
});

test.describe("масштабирование текста", () => {
  test.use({ viewport: { width: 320, height: 800 } });

  test("200 % текста не ломает вход и задания", async ({ page }) => {
    await page.goto("/login");
    await page.evaluate(() => {
      document.documentElement.style.fontSize = "200%";
    });
    await expectNoPageOverflow(page);
    await expect(page.getByRole("button", { name: "Войти", exact: true })).toBeVisible();

    await loginStudent(page);
    await page.goto("/homework");
    await page.evaluate(() => {
      document.documentElement.style.fontSize = "200%";
    });
    await expectNoPageOverflow(page);
    await expect(page.getByRole("link", { name: "Открыть урок" }).first()).toBeVisible();
  });
});

test("sticky-шапка не перекрывает задание после перехода", async ({ page }) => {
  await page.setViewportSize({ width: 375, height: 812 });
  await loginStudent(page);
  await page.goto(LESSON_URL);
  await expect(page.getByRole("heading", { level: 1 })).toContainText("Счёт от 1 до 10");

  await page.getByRole("button", { name: "Перейти к заданию 4" }).click();
  await expect(page.locator("#exercise-ex-04")).toBeFocused();
  const positions = await page.evaluate(() => {
    const header = document.querySelector(".topbar")?.getBoundingClientRect();
    const exercise = document.querySelector("#exercise-ex-04")?.getBoundingClientRect();
    return { headerBottom: header?.bottom ?? 0, exerciseTop: exercise?.top ?? 0 };
  });
  expect(positions.exerciseTop).toBeGreaterThanOrEqual(positions.headerBottom);
});
