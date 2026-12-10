import { describe, expect, it } from "vitest";
import { compileExpression, MAX_EXPRESSION_LENGTH } from "./expression";

function evaluate(source: string, x = 0): number {
  const compiled = compileExpression(source);
  expect(compiled.ok, source).toBe(true);
  if (!compiled.ok) {
    return Number.NaN;
  }
  return compiled.evaluate(x);
}

describe("безопасный парсер expr", () => {
  it("соблюдает приоритеты, скобки и степень", () => {
    expect(evaluate("2+3*4")).toBe(14);
    expect(evaluate("(2+3)*4")).toBe(20);
    expect(evaluate("2^3^2")).toBe(512);
    expect(evaluate("-2^2")).toBe(-4);
    expect(evaluate("2^-3")).toBeCloseTo(0.125, 8);
  });

  it("поддерживает x, константы и функции в радианах", () => {
    expect(evaluate("2*x+1", 3)).toBe(7);
    expect(evaluate("sin(pi/2)")).toBeCloseTo(1, 8);
    expect(evaluate("cos(0)")).toBe(1);
    expect(evaluate("tan(0)")).toBe(0);
    expect(evaluate("sqrt(9)+abs(-2)")).toBe(5);
    expect(evaluate("e", 0)).toBeCloseTo(Math.E, 8);
    expect(evaluate("ln(e)")).toBeCloseTo(1, 8);
    expect(evaluate("log(e)")).toBeCloseTo(1, 8);
    expect(evaluate("lg(100)")).toBeCloseTo(2, 8);
    expect(evaluate("exp(0)")).toBeCloseTo(1, 8);
  });

  it("возвращает ошибку вместо исключения на мусоре", () => {
    for (const source of ["", "   ", "2+", "(2+3", "2+3)", "sin()", "1..2", "2$3"]) {
      expect(compileExpression(source).ok, source).toBe(false);
    }
  });

  it("не исполняет произвольный код (никакого eval)", () => {
    for (const source of [
      "alert(1)",
      "eval('2+2')",
      "Function('return 1')",
      "x.constructor",
      "window.location",
      "2;3",
    ]) {
      expect(compileExpression(source).ok, source).toBe(false);
    }
  });

  it("ограничивает длину выражения", () => {
    expect(compileExpression("1".repeat(MAX_EXPRESSION_LENGTH + 1)).ok).toBe(false);
    expect(compileExpression(`1+${"1".repeat(MAX_EXPRESSION_LENGTH - 2)}`).ok).toBe(true);
  });

  it("деление на ноль даёт NaN, а не падение", () => {
    expect(Number.isNaN(evaluate("1/0"))).toBe(true);
    expect(Number.isNaN(evaluate("sqrt(-1)"))).toBe(true);
    expect(Number.isNaN(evaluate("log(0)"))).toBe(true);
    expect(Number.isNaN(evaluate("lg(-1)"))).toBe(true);
  });
});
