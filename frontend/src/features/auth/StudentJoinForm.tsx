import { useState, type ChangeEvent, type FormEvent } from "react";
import { useNavigate } from "react-router-dom";
import { isApiError } from "../../shared/api";
import { useT } from "../../shared/i18n";
import { Alert, Button, Input } from "../../shared/ui";
import { useAuth } from "./AuthProvider";
import { errorText } from "./errors";
import {
  firstErrorField,
  hasErrors,
  validateStudentLogin,
  type FieldErrors,
  type StudentLoginValues,
} from "./validation";

const FIELD_IDS: Record<keyof StudentLoginValues, string> = {
  inviteCode: "join-code",
  login: "join-login",
  password: "join-password",
};

/** Вход ученика: код класса + логин + пароль, без email (ADR-005). */
export function StudentJoinForm() {
  const t = useT();
  const navigate = useNavigate();
  const { loginStudent } = useAuth();

  const [values, setValues] = useState<StudentLoginValues>({
    inviteCode: "",
    login: "",
    password: "",
  });
  const [errors, setErrors] = useState<FieldErrors<StudentLoginValues>>({});
  const [formError, setFormError] = useState<string | null>(null);
  const [loading, setLoading] = useState(false);

  const update =
    (field: keyof StudentLoginValues) => (event: ChangeEvent<HTMLInputElement>) => {
      const value = event.target.value;
      setValues((prev) => ({ ...prev, [field]: value }));
      setErrors((prev) => ({ ...prev, [field]: undefined }));
      setFormError(null);
    };

  const onSubmit = async (event: FormEvent<HTMLFormElement>) => {
    event.preventDefault();
    const nextErrors = validateStudentLogin(values);
    setErrors(nextErrors);
    if (hasErrors(nextErrors)) {
      const field = firstErrorField(nextErrors, ["inviteCode", "login", "password"]);
      if (field) {
        document.getElementById(FIELD_IDS[field])?.focus();
      }
      return;
    }

    setLoading(true);
    setFormError(null);
    try {
      await loginStudent({
        inviteCode: values.inviteCode.trim().toUpperCase(),
        login: values.login.trim(),
        password: values.password,
      });
      navigate("/dashboard", { replace: true });
    } catch (error) {
      setFormError(
        isApiError(error) && error.status === 401
          ? t("join.error.invalid")
          : errorText(error, t, "join.error.invalid"),
      );
    } finally {
      setLoading(false);
    }
  };

  return (
    <form className="auth-form" onSubmit={onSubmit} noValidate>
      {formError ? <Alert variant="error">{formError}</Alert> : null}

      <Input
        id={FIELD_IDS.inviteCode}
        label={t("join.code")}
        autoComplete="off"
        autoCapitalize="characters"
        spellCheck={false}
        placeholder={t("join.codePlaceholder")}
        hint={t("join.codeHint")}
        value={values.inviteCode}
        onChange={update("inviteCode")}
        error={errors.inviteCode ? t(errors.inviteCode) : undefined}
        required
      />

      <Input
        id={FIELD_IDS.login}
        label={t("join.login")}
        autoComplete="username"
        autoCapitalize="none"
        spellCheck={false}
        placeholder={t("join.loginPlaceholder")}
        hint={t("join.loginHint")}
        value={values.login}
        onChange={update("login")}
        error={errors.login ? t(errors.login) : undefined}
        required
      />

      <Input
        id={FIELD_IDS.password}
        label={t("join.password")}
        type="password"
        autoComplete="current-password"
        value={values.password}
        onChange={update("password")}
        error={errors.password ? t(errors.password) : undefined}
        required
      />

      <Button type="submit" size="lg" fullWidth loading={loading}>
        {loading ? t("join.loading") : t("join.submit")}
      </Button>
    </form>
  );
}
