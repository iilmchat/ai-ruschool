import { cleanup, render, screen } from "@testing-library/react";
import { afterEach, describe, expect, it } from "vitest";
import App from "./App";

// Явная очистка DOM между тестами (vitest globals выключены).
afterEach(cleanup);

describe("App (каркас S-01)", () => {
  it("показывает название платформы", () => {
    render(<App />);
    expect(screen.getByRole("heading", { level: 1, name: "ai-ruschool" })).toBeDefined();
  });

  it("показывает описание на русском языке", () => {
    render(<App />);
    expect(screen.getByText(/Интерактивная школьная программа/i)).toBeDefined();
  });
});
