import { Link } from "react-router-dom";
import { useT } from "../shared/i18n";
import { Card } from "../shared/ui";
import { DEMO_LESSON_ID } from "../features/lesson";
import { useAuth } from "../features/auth";
import type { TranslationKey } from "../shared/i18n";

/** Дашборд роли: ученику — урок и домашка, учителю — ещё и класс. */
export function DashboardPage() {
  const t = useT();
  const { user } = useAuth();

  const leadKey: TranslationKey =
    user?.role === "teacher"
      ? "dashboard.teacherLead"
      : user?.role === "parent"
        ? "dashboard.parentLead"
        : "dashboard.studentLead";
  const isTeacher = user?.role === "teacher" || user?.role === "admin";

  return (
    <section>
      <header className="page-header">
        <h1>{t("dashboard.title")}</h1>
        {user ? (
          <p className="page-subtitle">
            {t("user.greeting", { name: user.displayName })} {t(leadKey)}
          </p>
        ) : (
          <p className="page-subtitle">{t(leadKey)}</p>
        )}
      </header>

      <div className="card-grid">
        <Card
          title={t("dashboard.continue.title")}
          actions={
            <Link className="ui-button ui-button--primary" to={`/lesson/${DEMO_LESSON_ID}`}>
              {t("dashboard.continue.action")}
            </Link>
          }
        >
          <p>{t("dashboard.continue.text")}</p>
        </Card>

        {user?.role === "student" ? (
          <Card
            title={t("dashboard.homework.title")}
            actions={
              <Link className="ui-button ui-button--secondary" to="/homework">
                {t("dashboard.homework.action")}
              </Link>
            }
          >
            <p>{t("dashboard.homework.text")}</p>
          </Card>
        ) : null}

        {isTeacher ? (
          <Card
            title={t("dashboard.teacher.title")}
            actions={
              <Link className="ui-button ui-button--secondary" to="/teacher">
                {t("dashboard.teacher.action")}
              </Link>
            }
          >
            <p>{t("dashboard.teacher.text")}</p>
          </Card>
        ) : null}

        <Card title={t("dashboard.progress.title")}>
          <p>{t("dashboard.progress.text")}</p>
          <p className="muted">{t("dashboard.empty")}</p>
        </Card>
      </div>
    </section>
  );
}
