import { useCallback, useEffect, useState } from "react";
import { api, type ClassSummary } from "../shared/api";
import { useT } from "../shared/i18n";
import { Alert, Button, Card, SpinnerBlock } from "../shared/ui";

type TeacherState =
  | { status: "loading" }
  | { status: "error" }
  | { status: "ready"; classes: ClassSummary[] };

/** Кабинет учителя: список классов и инвайт-коды (данные из SPEC § 2). */
export function TeacherPage() {
  const t = useT();
  const [state, setState] = useState<TeacherState>({ status: "loading" });

  const load = useCallback(async () => {
    setState({ status: "loading" });
    try {
      const classes = await api.listClasses();
      setState({ status: "ready", classes });
    } catch {
      setState({ status: "error" });
    }
  }, []);

  useEffect(() => {
    void load();
  }, [load]);

  return (
    <section>
      <header className="page-header">
        <h1>{t("teacher.title")}</h1>
        <p className="page-subtitle">{t("teacher.subtitle")}</p>
      </header>

      {state.status === "loading" ? <SpinnerBlock label={t("common.loading")} /> : null}

      {state.status === "error" ? (
        <div className="stack">
          <Alert variant="error">{t("teacher.error")}</Alert>
          <div>
            <Button variant="secondary" onClick={() => void load()}>
              {t("teacher.retry")}
            </Button>
          </div>
        </div>
      ) : null}

      {state.status === "ready" && state.classes.length === 0 ? (
        <Card title={t("teacher.empty.title")}>
          <p>{t("teacher.empty.text")}</p>
        </Card>
      ) : null}

      {state.status === "ready" && state.classes.length > 0 ? (
        <div className="card-grid">
          {state.classes.map((cls) => (
            <Card key={cls.id} title={cls.name}>
              <p className="muted">{t("teacher.class.grade", { grade: cls.grade })}</p>
              <p>{t("teacher.class.members", { count: cls.memberCount })}</p>
              <p className="invite">
                <span className="muted">{t("teacher.class.invite")}: </span>
                <code className="invite__code">{cls.inviteCode}</code>
              </p>
              <p className="hint">{t("teacher.class.inviteHint")}</p>
            </Card>
          ))}
        </div>
      ) : null}
    </section>
  );
}
