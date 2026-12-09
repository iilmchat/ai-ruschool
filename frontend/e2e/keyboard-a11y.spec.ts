import { expect, test } from "@playwright/test";
import { LESSON_URL, loginStudent } from "./helpers";

/**
 * Клавиатурный journey S-11a: skip-link, Tab-порядок форм, ловушка фокуса
 * модального окна и управление заданиями/подсказками с клавиатуры.
 */

test("skip-link ведёт в main, Tab идёт по форме", async ({ page }) => {
  await page.goto("/login");
  await page.keyboard.press("Tab");
  const skip = page.getByRole("link", { name: "Перейти к содержимому" });
  await expect(skip).toBeFocused();

  await page.keyboard.press("Enter");
  await expect(page.locator("main#main")).toBeFocused();

  await page.keyboard.press("Tab");
  await expect(page.getByLabel("Электронная почта")).toBeFocused();
  await page.keyboard.press("Tab");
  await expect(page.getByLabel("Пароль")).toBeFocused();
});

test("ошибки формы связаны с полями и объявляются", async ({ page }) => {
  await page.goto("/login");
  await page.getByRole("button", { name: "Войти", exact: true }).click();

  const email = page.getByLabel("Электронная почта");
  await expect(email).toHaveAttribute("aria-invalid", "true");
  const describedBy = await email.getAttribute("aria-describedby");
  expect(describedBy).toBeTruthy();
  await expect(page.locator(`#${describedBy?.split(" ")[0]}`)).toContainText(
    "Введите адрес почты",
  );
  await expect(email).toBeFocused();
});

test("модальное окно удерживает фокус и закрывается по Escape", async ({ page }) => {
  await page.goto("/");
  const trigger = page.getByRole("button", { name: "Как устроена школа" });
  await trigger.focus();
  await page.keyboard.press("Enter");

  const dialog = page.getByRole("dialog", { name: "Как устроена школа" });
  await expect(dialog).toBeVisible();
  await expect(dialog.getByRole("button", { name: "Закрыть окно" })).toBeFocused();

  for (let index = 0; index < 5; index += 1) {
    await page.keyboard.press("Tab");
    const inside = await page.evaluate(() =>
      Boolean(document.activeElement?.closest('[role="dialog"]')),
    );
    expect(inside).toBe(true);
  }

  await page.keyboard.press("Escape");
  await expect(dialog).toHaveCount(0);
  await expect(trigger).toBeFocused();
});

test("задания и подсказки доступны с клавиатуры, фокус переходит к карточке", async ({
  page,
}) => {
  await loginStudent(page);
  await page.goto(LESSON_URL);

  const nav = page.getByRole("button", { name: "Перейти к заданию 4" });
  await nav.focus();
  await page.keyboard.press("Enter");
  await expect(page.locator("#exercise-ex-04")).toBeFocused();

  const ex1 = page.getByRole("region", { name: "Задание 1" });
  const hint = ex1.getByRole("button", { name: "Подсказка 1 из 1" });
  await hint.focus();
  await page.keyboard.press("Enter");
  await expect(ex1.locator(".hint-list")).toContainText("Начни");

  await ex1.getByRole("radio", { name: "7" }).focus();
  await page.keyboard.press("Space");
  await expect(ex1.getByRole("radio", { name: "7" })).toBeChecked();

  const check = ex1.getByRole("button", { name: "Проверить", exact: true });
  await check.focus();
  await page.keyboard.press("Enter");
  await expect(ex1.getByText("Верно.")).toBeVisible();
});
