import { defineConfig, devices } from "@playwright/test";

/**
 * E2E-каркас S-07: реальный браузер против dev-сервера с типизированными
 * моками (VITE_API_MODE=mock), без backend и без docker-compose.
 * Порт 3221 отделён от ручного просмотра на 3220 (RULES § 5.9).
 */
const PORT = 3221;
const baseURL = process.env.E2E_BASE_URL ?? `http://127.0.0.1:${PORT}`;

export default defineConfig({
  testDir: "./e2e",
  fullyParallel: false,
  workers: 1,
  retries: process.env.CI ? 1 : 0,
  timeout: 60_000,
  expect: { timeout: 10_000 },
  reporter: [
    ["list"],
    ["html", { outputFolder: "playwright-report", open: "never" }],
  ],
  use: {
    baseURL,
    trace: "retain-on-failure",
    video: "retain-on-failure",
    screenshot: "only-on-failure",
  },
  projects: [
    {
      name: "chromium",
      // Полный Chromium из кэша Playwright: headless-shell для этой версии
      // может отсутствовать, а new headless mode даёт тот же результат.
      use: { ...devices["Desktop Chrome"], channel: "chromium" },
    },
  ],
  webServer: {
    command: `npm run dev -- --host 127.0.0.1 --port ${PORT} --strictPort`,
    url: baseURL,
    reuseExistingServer: !process.env.CI,
    timeout: 120_000,
    env: {
      ...process.env,
      VITE_API_MODE: "mock",
      VITE_API_BASE: "/api/v1",
    },
  },
});
