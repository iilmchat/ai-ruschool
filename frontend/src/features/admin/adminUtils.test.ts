import { describe, expect, it } from "vitest";
import {
  extraToJson,
  isQuotaWarning,
  parseExtraJson,
  quotaPercent,
  safeAuditMeta,
} from "./adminUtils";

describe("adminUtils", () => {
  it("считает процент квоты и предупреждает строго выше 80 %", () => {
    expect(quotaPercent(850, 1000)).toBe(85);
    expect(quotaPercent(0, 0)).toBeNull();
    expect(quotaPercent(10, -1)).toBeNull();
    expect(isQuotaWarning(80)).toBe(false);
    expect(isQuotaWarning(81)).toBe(true);
    expect(isQuotaWarning(null)).toBe(false);
  });

  it("разбирает JSON-редактор extra только как объект", () => {
    expect(parseExtraJson("")).toEqual({ ok: true, value: {} });
    expect(parseExtraJson('{"folderId":"b1"}')).toEqual({
      ok: true,
      value: { folderId: "b1" },
    });
    expect(parseExtraJson("[]").ok).toBe(false);
    expect(parseExtraJson("null").ok).toBe(false);
    expect(parseExtraJson("{oops}").ok).toBe(false);
    expect(extraToJson({})).toBe("{}");
    expect(extraToJson({ folderId: "b1" })).toContain("folderId");
  });

  it("не раскрывает ключи и секреты в meta аудита", () => {
    const safe = safeAuditMeta({
      providerId: "p-openai",
      apiKey: "sk-secret",
      monthlyTokenLimit: 1000,
      password: "secret",
    });
    expect(safe).toEqual({ providerId: "p-openai", monthlyTokenLimit: 1000 });
  });
});
