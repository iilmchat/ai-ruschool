import { Link } from "react-router-dom";
import { useT } from "../shared/i18n";
import { Card } from "../shared/ui";
import { useAuth } from "../features/auth";

/** Публичная главная: объясняет пользу и ведёт на вход. */
export function LandingPage() {
  const t = useT();
  const { status } = useAuth();
  const primaryTarget = status === "authenticated" ? "/dashboard" : "/join";
  const secondaryTarget = status === "authenticated" ? "/dashboard" : "/login";

  return (
    <div className="home">
      <section className="hero" aria-labelledby="home-title">
        <p className="hero__eyebrow">{t("app.tagline")}</p>
        <h1 id="home-title">{t("home.title")}</h1>
        <p className="hero__lead">{t("home.lead")}</p>
        <div className="hero__actions">
          <Link className="ui-button ui-button--primary ui-button--lg" to={primaryTarget}>
            {status === "authenticated" ? t("nav.dashboard") : t("home.cta.join")}
          </Link>
          <Link className="ui-button ui-button--secondary ui-button--lg" to={secondaryTarget}>
            {status === "authenticated" ? t("nav.homework") : t("home.cta.login")}
          </Link>
        </div>
      </section>

      <div className="card-grid">
        <Card title={t("home.card.lessons.title")}>
          <p>{t("home.card.lessons.text")}</p>
        </Card>
        <Card title={t("home.card.check.title")}>
          <p>{t("home.card.check.text")}</p>
        </Card>
        <Card title={t("home.card.pace.title")}>
          <p>{t("home.card.pace.text")}</p>
        </Card>
      </div>
    </div>
  );
}
