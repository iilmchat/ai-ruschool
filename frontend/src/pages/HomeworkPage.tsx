import { useT } from "../shared/i18n";
import { Card } from "../shared/ui";

/** Домашние задания — заглушка до S-09 (due_at, статусы, ревью). */
export function HomeworkPage() {
  const t = useT();
  return (
    <section>
      <header className="page-header">
        <h1>{t("homework.title")}</h1>
        <p className="page-subtitle">{t("homework.subtitle")}</p>
      </header>

      <Card title={t("homework.empty.title")}>
        <p>{t("homework.empty.text")}</p>
      </Card>
    </section>
  );
}
