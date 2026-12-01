import { Link } from "react-router-dom";
import { useT } from "../shared/i18n";
import { AuthPage, PublicOnly, RegisterForm } from "../features/auth";

/** Регистрация учителя/родителя (учеников добавляет учитель). */
export function RegisterPage() {
  const t = useT();
  return (
    <PublicOnly>
      <AuthPage
        title={t("register.title")}
        subtitle={t("register.subtitle")}
        footer={
          <div className="auth-links">
            <Link to="/login">{t("register.haveAccount")}</Link>
            <span>
              {t("register.studentNote")} <Link to="/join">{t("register.studentLink")}</Link>
            </span>
          </div>
        }
      >
        <RegisterForm />
      </AuthPage>
    </PublicOnly>
  );
}
