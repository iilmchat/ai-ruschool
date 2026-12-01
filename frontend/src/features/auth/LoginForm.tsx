import { useState, type ChangeEvent, type FormEvent } from "react";
import { useLocation, useNavigate } from "react-router-dom";
import { isApiError } from "../../shared/api";
import { useT } from "../../shared/i18n";
import { Alert, Button, Input } from "../../shared/ui";
import { useAuth } from "./AuthProvider";
import { errorText } from "./errors";
import {
  firstErrorField,
  hasErrors,
  validateEmailLogin,
  type EmailLoginValues,
  type FieldErrors,
} from "./validation";

const FIELD_IDS: Record<keyof EmailLoginValues, string> = {
  email: "login-email",
  password: "login-password",
};

function redirectTarget(state: unknown): string {
  const from = (state as { from?: unknown } | null)?.from;
  return typeof from === "string" && from.startsWith("/") && !from.startsWith("//")
    ? from
    : "/dashboard";
}

/** Форма входа учителя/родителя: email + пароль, валидация и состояния. */
export function LoginForm() {
  const t = useT();
  const navigate = useNavigate();
  const location = useLocation();
  const { login } = useAuth();

  const [values, setValues] = useState<EmailLoginValues>({ email: "", password: "" });
  const [errors, setErrors] = useState<FieldErrors<EmailLoginValues>>({});
  const [formError, setFormError] = useState<string | null>(null);
  const [loading, setLoading] = useState(false);

  const update =
    (field: keyof EmailLoginValues) => (event: ChangeEvent<HTMLInputElement>) => {
      const value = event.target.value;
      setValues((prev) => ({ ...prev, [field]: value }));
      setErrors((prev) => ({ ...prev, [field]: undefined }));
      setFormError(null);
    };

  const onSubmit = async (event: FormEvent<HTMLFormElement>) => {
    event.preventDefault();
    const nextErrors = validateEmailLogin(values);
    setErrors(nextErrors);
    if (hasErrors(nextErrors)) {
      const field = firstErrorField(nextErrors, ["email", "password"]);
      if (field) {
        document.getElementById(FIELD_IDS[field])?.focus();
      }
      return;
    }

    setLoading(true);
    setFormError(null);
    try {
      await login({ email: values.email.trim(), password: values.password });
      navigate(redirectTarget(location.state), { replace: true });
    } catch (error) {
      setFormError(
        isApiError(error) && error.status === 401
          ? t("login.error.invalid")
          : errorText(error, t, "login.error.invalid"),
      );
    } finally {
      setLoading(false);
    }
  };

  return (
    <form className="auth-form" onSubmit={onSubmit} noValidate>
      {formError ? <Alert variant="error">{formError}</Alert> : null}

      <Input
        id={FIELD_IDS.email}
        label={t("login.email")}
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
        label={t("login.password")}
        type="password"
        autoComplete="current-password"
        value={values.password}
        onChange={update("password")}
        error={errors.password ? t(errors.password) : undefined}
        required
      />

      <Button type="submit" size="lg" fullWidth loading={loading}>
        {loading ? t("login.loading") : t("login.submit")}
      </Button>
    </form>
  );
}
