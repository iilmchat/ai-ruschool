import { describe, expect, it } from "vitest";
import { ru, translate } from "./ru";
import { formatDate } from "./translate";

describe("i18n RU", () => {
  it("возвращает строку словаря по ключу", () => {
    expect(translate("app.name")).toBe("ai-ruschool");
  });

  it("подставляет параметры в шаблон", () => {
    expect(translate("user.greeting", { name: "Маша" })).toBe("Привет, Маша!");
  });

  it("оставляет неизвестный параметр как есть", () => {
    expect(translate("user.greeting", { other: 1 })).toBe("Привет, {name}!");
  });

  it("не содержит пустых значений", () => {
    const empty = Object.entries(ru).filter(([, value]) => value.trim().length === 0);
    expect(empty).toEqual([]);
  });

  it("форматирует ISO-дату по-русски", () => {
    expect(formatDate("2026-12-01T10:00:00Z")).toContain("2026");
  });

  it("возвращает исходную строку для невалидной даты", () => {
    expect(formatDate("не дата")).toBe("не дата");
  });
});
