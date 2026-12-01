import { describe, expect, it } from "vitest";
import {
  firstErrorField,
  hasErrors,
  validateEmailLogin,
  validateRegister,
  validateStudentLogin,
} from "./validation";

describe("валидация форм входа", () => {
  it("требует email и пароль", () => {
    const errors = validateEmailLogin({ email: " ", password: "" });
    expect(errors).toEqual({
      email: "validation.emailRequired",
      password: "validation.passwordRequired",
    });
    expect(hasErrors(errors)).toBe(true);
    expect(firstErrorField(errors, ["email", "password"])).toBe("email");
  });

  it("ловит некорректный email", () => {
    expect(validateEmailLogin({ email: "teacher@", password: "secret" })).toEqual({
      email: "validation.emailInvalid",
    });
    expect(validateEmailLogin({ email: "teacher@ruschool.dev", password: "secret" })).toEqual({});
  });

  it("проверяет код класса, логин и длину пароля ученика", () => {
    const errors = validateStudentLogin({ inviteCode: "M!", login: "m", password: "123" });
    expect(errors).toEqual({
      inviteCode: "validation.codeFormat",
      login: "validation.loginLength",
      password: "validation.passwordLength",
    });
    expect(
      validateStudentLogin({ inviteCode: "MAT-1A", login: "masha", password: "masha123" }),
    ).toEqual({});
  });

  it("принимает код класса в нижнем регистре и с пробелами", () => {
    expect(
      validateStudentLogin({ inviteCode: " mat-1a ", login: " masha ", password: "masha123" }),
    ).toEqual({});
  });

  it("проверяет регистрацию: имя, email, пароль", () => {
    const errors = validateRegister({
      role: "teacher",
      displayName: "А",
      email: "not-an-email",
      password: "123",
    });
    expect(errors).toEqual({
      displayName: "validation.nameLength",
      email: "validation.emailInvalid",
      password: "validation.passwordLength",
    });
    expect(
      validateRegister({
        role: "parent",
        displayName: "Ольга Ивановна",
        email: "parent@ruschool.dev",
        password: "parent123",
      }),
    ).toEqual({});
  });

  it("пустой набор ошибок означает, что форма валидна", () => {
    expect(hasErrors({})).toBe(false);
    expect(firstErrorField({}, ["email", "password"])).toBeNull();
  });
});
