import { Link } from "react-router-dom";
import { IS_MOCK_MODE } from "../shared/api";
import { useT } from "../shared/i18n";
import { Alert } from "../shared/ui";
import { AuthPage, LoginForm, PublicOnly } from "../features/auth";

/** Вход учителя/родителя по email. */
export function LoginPage() {
  const t = useT();
  return (
    <PublicOnly>
      <AuthPage
        title={t("login.title")}
        subtitle={t("login.subtitle")}
        demo={
          IS_MOCK_MODE ? (
            <Alert variant="info">
              <strong>{t("login.demo.title")}.</strong> {t("login.demo.text")}
            </Alert>
          ) : undefined
        }
        footer={
          <div className="auth-links">
            <Link to="/join">{t("login.studentLink")}</Link>
            <Link to="/register">{t("login.registerLink")}</Link>
          </div>
        }
      >
        <LoginForm />
      </AuthPage>
    </PublicOnly>
  );
}
