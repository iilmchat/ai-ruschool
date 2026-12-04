import { describe, expect, it } from "vitest";
import { ApiError } from "../../shared/api";
import { translate } from "../../shared/i18n";
import { errorText } from "./errors";

describe("маппинг ошибок API", () => {
  it("переводит известные data.code в дружелюбные RU-тексты", () => {
    expect(errorText(new ApiError(422, "validation_error", "bad"), translate)).toBe(
      "Проверьте заполнение полей и попробуйте ещё раз.",
    );
    expect(errorText(new ApiError(403, "forbidden", "no"), translate)).toBe(
      "Недостаточно прав для этого действия.",
    );
    expect(errorText(new ApiError(413, "file_too_large", "big"), translate)).toBe(
      "Файл больше 10 МБ. Выберите файл поменьше.",
    );
    expect(errorText(new ApiError(401, "invalid_credentials", "no"), translate)).toBe(
      "Неверный логин или пароль.",
    );
    expect(errorText(new ApiError(403, "self_protection", "no"), translate)).toBe(
      "Нельзя изменить собственную учётную запись.",
    );
    expect(errorText(new ApiError(429, "rate_limited", "slow"), translate)).toContain(
      "Слишком много запросов",
    );
  });

  it("для неизвестного кода показывает сообщение backend", () => {
    expect(errorText(new ApiError(409, "custom_code", "Своё сообщение"), translate)).toBe(
      "Своё сообщение",
    );
  });

  it("сетевой сбой и неизвестная ошибка получают общий текст", () => {
    expect(errorText(new ApiError(0, "network_error", ""), translate)).toContain("Сеть");
    expect(errorText(new Error("boom"), translate)).toContain("Что-то пошло не так");
  });
});
