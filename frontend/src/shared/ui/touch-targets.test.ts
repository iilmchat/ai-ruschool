import { readFileSync } from "node:fs";
import { resolve } from "node:path";
import { describe, expect, it } from "vitest";

/**
 * Статическая проверка DoD «тач-цели ≥ 44px»: ключевые интерактивные элементы
 * ui-kit обязаны использовать токен --tap-target = 44px. CSS не вычисляется
 * в jsdom, поэтому проверяем исходник правил.
 */
const uiCss = readFileSync(resolve(process.cwd(), "src/shared/ui/ui.css"), "utf-8");
const baseCss = readFileSync(resolve(process.cwd(), "src/index.css"), "utf-8");

function ruleBlock(css: string, selector: string): string {
  const start = css.indexOf(selector);
  expect(start, `правило ${selector} найдено`).toBeGreaterThan(-1);
  const end = css.indexOf("}", start);
  return css.slice(start, end);
}

describe("тач-цели ui-kit", () => {
  it("токен тач-цели равен 44px", () => {
    expect(baseCss).toContain("--tap-target: 44px");
  });

  it("кнопка не ниже 44px", () => {
    expect(ruleBlock(uiCss, ".ui-button {")).toContain("min-height: var(--tap-target)");
  });

  it("поле ввода не ниже 44px", () => {
    expect(ruleBlock(uiCss, ".ui-input {")).toContain("min-height: var(--tap-target)");
  });

  it("кнопка закрытия модального окна не меньше 44×44px", () => {
    const block = ruleBlock(uiCss, ".ui-modal__close {");
    expect(block).toContain("min-width: var(--tap-target)");
    expect(block).toContain("min-height: var(--tap-target)");
  });

  it("крупный вариант кнопки — 56px", () => {
    expect(ruleBlock(uiCss, ".ui-button--lg {")).toContain("min-height: 56px");
  });
});
