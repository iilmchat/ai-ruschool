import react from "@vitejs/plugin-react";
import { defineConfig } from "vitest/config";

// Dev-сервер: порт 3210 (ADR-008); прокси /api → backend (API_PROXY в compose).
export default defineConfig({
  plugins: [react()],
  server: {
    host: true,
    port: 3210,
    // Мок-фикстура урока импортируется из ../content (read-only, зона S-10).
    fs: {
      allow: [".."],
    },
    proxy: {
      "/api": {
        target: process.env.API_PROXY ?? "http://localhost:8040",
        changeOrigin: true,
      },
    },
  },
  test: {
    environment: "jsdom",
    setupFiles: ["./src/test/setup.ts"],
    // E2E Playwright-тесты живут в e2e/ и запускаются отдельной командой.
    include: ["src/**/*.{test,spec}.{ts,tsx}"],
  },
});
