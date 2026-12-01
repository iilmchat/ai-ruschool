import { Link } from "react-router-dom";
import { IS_MOCK_MODE } from "../shared/api";
import { useT } from "../shared/i18n";
import { Alert } from "../shared/ui";
import { AuthPage, PublicOnly, StudentJoinForm } from "../features/auth";

/** Вход ученика по инвайт-коду класса + логину (без email). */
export function JoinPage() {
  const t = useT();
  return (
    <PublicOnly>
      <AuthPage
        title={t("join.title")}
        subtitle={t("join.subtitle")}
        demo={
          IS_MOCK_MODE ? (
            <Alert variant="info">
              <strong>{t("join.demo.title")}.</strong> {t("join.demo.text")}
            </Alert>
          ) : undefined
        }
        footer={
          <div className="auth-links">
            <Link to="/login">{t("join.teacherLink")}</Link>
          </div>
        }
      >
        <StudentJoinForm />
      </AuthPage>
    </PublicOnly>
  );
}
