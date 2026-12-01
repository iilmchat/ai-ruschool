import { Link, useParams } from "react-router-dom";
import { useT } from "../shared/i18n";
import { Card } from "../shared/ui";

/** Заглушка плеера урока: маршрут и навигация готовы, контент — S-08. */
export function LessonPage() {
  const t = useT();
  const { id } = useParams<{ id: string }>();
  const lessonId = id && id.length > 0 ? id : "1";

  return (
    <section>
      <header className="page-header">
        <h1>{t("lesson.title")}</h1>
        <p className="page-subtitle">{t("lesson.subtitle", { id: lessonId })}</p>
      </header>

      <Card title={t("lesson.soon.title")}>
        <p>{t("lesson.soon.text")}</p>
        <Link className="ui-button ui-button--secondary" to="/dashboard">
          {t("lesson.back")}
        </Link>
      </Card>
    </section>
  );
}
