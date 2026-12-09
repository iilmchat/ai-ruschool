import { expect, test } from "@playwright/test";

/**
 * Сквозной путь ученика (S-07, мок-API):
 * главная → вход по инвайт-коду → дашборд → выход → вход учителя →
 * кабинет с классом и инвайт-кодом MAT-1A.
 */
test("ученик входит по коду класса и видит свой дашборд", async ({ page }) => {
  await page.goto("/");
  await expect(
    page.getByRole("heading", { level: 1, name: "Учиться — это интересно!" }),
  ).toBeVisible();

  await page.getByRole("link", { name: "Войти по коду", exact: true }).click();
  await expect(page).toHaveURL(/\/join$/);

  await page.getByLabel("Код класса").fill("mat-1a");
  await page.getByLabel("Логин").fill("masha");
  await page.getByLabel("Пароль").fill("masha123");
  await page.getByRole("button", { name: "Войти в класс" }).click();

  await expect(page).toHaveURL(/\/dashboard$/);
  await expect(page.getByRole("heading", { level: 1, name: "Моя главная" })).toBeVisible();
  await expect(page.getByText("Привет, Маша!")).toBeVisible();
  await expect(page.getByText("Ученик")).toBeVisible();
  await expect(page.getByRole("link", { name: "Кабинет учителя" })).toHaveCount(0);
});

test("ученику закрыт кабинет учителя", async ({ page }) => {
  await page.goto("/join");
  await page.getByLabel("Код класса").fill("MAT-1A");
  await page.getByLabel("Логин").fill("masha");
  await page.getByLabel("Пароль").fill("masha123");
  await page.getByRole("button", { name: "Войти в класс" }).click();
  await expect(page.getByRole("heading", { level: 1, name: "Моя главная" })).toBeVisible();

  await page.goto("/teacher");
  await expect(page).toHaveURL(/\/dashboard$/);
});

test("учитель входит и видит класс с инвайт-кодом, затем выходит", async ({ page }) => {
  await page.goto("/login");
  await page.getByLabel("Электронная почта").fill("teacher@ruschool.dev");
  await page.getByLabel("Пароль").fill("teacher123");
  await page.getByRole("button", { name: "Войти", exact: true }).click();

  await expect(page.getByRole("heading", { level: 1, name: "Моя главная" })).toBeVisible();
  await page.getByRole("link", { name: "Кабинет учителя" }).click();

  await expect(page.getByRole("heading", { level: 1, name: "Кабинет учителя" })).toBeVisible();
  await expect(page.getByRole("tab", { name: /Обзор/ })).toHaveAttribute("aria-selected", "true");
  await expect(page.getByRole("heading", { level: 3, name: "Ученики" })).toBeVisible();
  await expect(page.getByText("MAT-1A")).toBeVisible();

  await page.getByRole("button", { name: "Выйти" }).click();
  await expect(page).toHaveURL(/\/$/);
  await expect(page.getByRole("link", { name: "Войти по коду", exact: true })).toBeVisible();
});

test("неверный пароль показывает понятную ошибку и остаётся на форме", async ({ page }) => {
  await page.goto("/login");
  await page.getByLabel("Электронная почта").fill("teacher@ruschool.dev");
  await page.getByLabel("Пароль").fill("wrong-password");
  await page.getByRole("button", { name: "Войти", exact: true }).click();

  await expect(
    page.getByText("Не получилось войти. Проверьте почту и пароль."),
  ).toBeVisible();
  await expect(page.getByRole("heading", { level: 1, name: "Вход" })).toBeVisible();
});

test("пустая форма ученика подсвечивает поля", async ({ page }) => {
  await page.goto("/join");
  await page.getByRole("button", { name: "Войти в класс" }).click();

  await expect(page.getByText("Введите код класса")).toBeVisible();
  await expect(page.getByText("Введите логин")).toBeVisible();
  await expect(page.getByText("Введите пароль")).toBeVisible();
});
