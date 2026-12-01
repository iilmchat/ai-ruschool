import type { TranslationKey } from "../../shared/i18n";

export interface EmailLoginValues {
  email: string;
  password: string;
}

export interface StudentLoginValues {
  inviteCode: string;
  login: string;
  password: string;
}

export interface RegisterValues {
  role: "teacher" | "parent";
  displayName: string;
  email: string;
  password: string;
}

export type FieldErrors<T> = Partial<Record<keyof T, TranslationKey>>;

const EMAIL_PATTERN = /^[^\s@]+@[^\s@]+\.[^\s@]+$/;
const CODE_PATTERN = /^[A-Za-z0-9-]+$/;

/** Валидация входа взрослых (email + пароль). */
export function validateEmailLogin(values: EmailLoginValues): FieldErrors<EmailLoginValues> {
  const errors: FieldErrors<EmailLoginValues> = {};
  const email = values.email.trim();
  if (email.length === 0) {
    errors.email = "validation.emailRequired";
  } else if (!EMAIL_PATTERN.test(email)) {
    errors.email = "validation.emailInvalid";
  }
  if (values.password.length === 0) {
    errors.password = "validation.passwordRequired";
  }
  return errors;
}

/** Валидация входа ученика (код класса + логин + пароль, без email). */
export function validateStudentLogin(
  values: StudentLoginValues,
): FieldErrors<StudentLoginValues> {
  const errors: FieldErrors<StudentLoginValues> = {};
  const code = values.inviteCode.trim();
  if (code.length === 0) {
    errors.inviteCode = "validation.codeRequired";
  } else if (code.length < 3 || code.length > 32 || !CODE_PATTERN.test(code)) {
    errors.inviteCode = "validation.codeFormat";
  }
  const login = values.login.trim();
  if (login.length === 0) {
    errors.login = "validation.loginRequired";
  } else if (login.length < 2 || login.length > 32) {
    errors.login = "validation.loginLength";
  }
  if (values.password.length === 0) {
    errors.password = "validation.passwordRequired";
  } else if (values.password.length < 6) {
    errors.password = "validation.passwordLength";
  }
  return errors;
}

/** Валидация регистрации учителя/родителя. */
export function validateRegister(values: RegisterValues): FieldErrors<RegisterValues> {
  const errors: FieldErrors<RegisterValues> = {};
  const name = values.displayName.trim();
  if (name.length === 0) {
    errors.displayName = "validation.nameRequired";
  } else if (name.length < 2 || name.length > 60) {
    errors.displayName = "validation.nameLength";
  }
  const email = values.email.trim();
  if (email.length === 0) {
    errors.email = "validation.emailRequired";
  } else if (!EMAIL_PATTERN.test(email)) {
    errors.email = "validation.emailInvalid";
  }
  if (values.password.length === 0) {
    errors.password = "validation.passwordRequired";
  } else if (values.password.length < 6) {
    errors.password = "validation.passwordLength";
  }
  return errors;
}

export function hasErrors<T>(errors: FieldErrors<T>): boolean {
  return Object.keys(errors).length > 0;
}

export function firstErrorField<T extends object>(
  errors: FieldErrors<T>,
  order: Array<keyof T>,
): keyof T | null {
  for (const field of order) {
    if (errors[field]) {
      return field;
    }
  }
  return null;
}
