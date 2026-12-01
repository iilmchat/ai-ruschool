import { useState, type ChangeEvent, type FormEvent } from "react";
import { useNavigate } from "react-router-dom";
import { isApiError } from "../../shared/api";
import { useT } from "../../shared/i18n";
import { cx } from "../../shared/lib/cx";
import { Alert, Button, Input } from "../../shared/ui";
import { useAuth } from "./AuthProvider";
import { errorText } from "./errors";
import {
  firstErrorField,
  hasErrors,
  validateRegister,
  type FieldErrors,
  type RegisterValues,
} from "./validation";

const FIELD_IDS: Record<Exclude<keyof RegisterValues, "role">, string> = {
  displayName: "register-name",
  email: "register-email",
  password: "register-password",
};

const ROLE_OPTIONS = [
  {
    value: "teacher",
    titleKey: "register.role.teacher",
    hintKey: "register.role.teacherHint",
  },
  {
    value: "parent",
    titleKey: "register.role.parent",
    hintKey: "register.role.parentHint",
  },
] as const;

/** Регистрация учителя/родителя: роль, имя, email, пароль. */
export function RegisterForm() {
  const t = useT();
  const navigate = useNavigate();
  const { register } = useAuth();

  const [values, setValues] = useState<RegisterValues>({
    role: "teacher",
    displayName: "",
    email: "",
    password: "",
  });
  const [errors, setErrors] = useState<FieldErrors<RegisterValues>>({});
  const [formError, setFormError] = useState<string | null>(null);
  const [loading, setLoading] = useState(false);

  const update =
    (field: Exclude<keyof RegisterValues, "role">) =>
    (event: ChangeEvent<HTMLInputElement>) => {
      const value = event.target.value;
      setValues((prev) => ({ ...prev, [field]: value }));
      setErrors((prev) => ({ ...prev, [field]: undefined }));
      setFormError(null);
    };

  const onSubmit = async (event: FormEvent<HTMLFormElement>) => {
    event.preventDefault();
    const nextErrors = validateRegister(values);
    setErrors(nextErrors);
    if (hasErrors(nextErrors)) {
      const field = firstErrorField(nextErrors, ["displayName", "email", "password"]);
      if (field && field !== "role") {
        document.getElementById(FIELD_IDS[field])?.focus();
      }
      return;
    }

    setLoading(true);
    setFormError(null);
    try {
      await register({
        role: values.role,
        displayName: values.displayName.trim(),
        email: values.email.trim(),
        password: values.password,
      });
      navigate("/dashboard", { replace: true });
    } catch (error) {
      setFormError(
        isApiError(error) && (error.status === 409 || error.code === "email_taken")
          ? t("register.error.emailTaken")
          : errorText(error, t),
      );
    } finally {
      setLoading(false);
    }
  };

  return (
    <form className="auth-form" onSubmit={onSubmit} noValidate>
      {formError ? <Alert variant="error">{formError}</Alert> : null}

      <fieldset className="ui-field role-field">
        <legend className="ui-field__label">{t("register.role")}</legend>
        <div className="role-options">
          {ROLE_OPTIONS.map((option) => (
            <label
              key={option.value}
              className={cx(
                "role-option",
                values.role === option.value && "role-option--active",
              )}
            >
              <input
                type="radio"
                name="register-role"
                value={option.value}
                checked={values.role === option.value}
                onChange={() => {
                  setValues((prev) => ({ ...prev, role: option.value }));
                  setFormError(null);
                }}
              />
              <span className="role-option__text">
                <span className="role-option__title">{t(option.titleKey)}</span>
                <span className="role-option__hint">{t(option.hintKey)}</span>
              </span>
            </label>
          ))}
        </div>
      </fieldset>

      <Input
        id={FIELD_IDS.displayName}
        label={t("register.name")}
        autoComplete="name"
        placeholder={t("register.namePlaceholder")}
        hint={t("register.nameHint")}
        value={values.displayName}
        onChange={update("displayName")}
        error={errors.displayName ? t(errors.displayName) : undefined}
        required
      />

      <Input
        id={FIELD_IDS.email}
        label={t("register.email")}
        type="email"
        autoComplete="email"
        inputMode="email"
        placeholder={t("login.emailPlaceholder")}
        value={values.email}
        onChange={update("email")}
        error={errors.email ? t(errors.email) : undefined}
        required
      />

      <Input
        id={FIELD_IDS.password}
        label={t("register.password")}
        type="password"
        autoComplete="new-password"
        hint={t("register.passwordHint")}
        value={values.password}
        onChange={update("password")}
        error={errors.password ? t(errors.password) : undefined}
        required
      />

      <Button type="submit" size="lg" fullWidth loading={loading}>
        {loading ? t("register.loading") : t("register.submit")}
      </Button>
    </form>
  );
}
