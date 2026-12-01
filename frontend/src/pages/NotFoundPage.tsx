import { Link } from "react-router-dom";
import { useT } from "../shared/i18n";
import { Card } from "../shared/ui";

/** 404: спокойный текст и путь назад. */
export function NotFoundPage() {
  const t = useT();
  return (
    <section>
      <header className="page-header">
        <h1>{t("notFound.title")}</h1>
      </header>
      <Card>
        <p>{t("notFound.text")}</p>
        <Link className="ui-button ui-button--primary" to="/">
          {t("notFound.action")}
        </Link>
      </Card>
    </section>
  );
}
