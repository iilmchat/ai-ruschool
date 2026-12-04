import { useCallback, useEffect, useState } from "react";
import { api, type AdminClass } from "../../shared/api";
import { useT } from "../../shared/i18n";
import { Alert, Button, EmptyState, SpinnerBlock } from "../../shared/ui";
import { errorText } from "../auth/errors";

/** Классы: агрегаты без персональных данных учеников. */
export function ClassesTab() {
  const t = useT();
  const [classes, setClasses] = useState<AdminClass[] | null>(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  const load = useCallback(async () => {
    setLoading(true);
    setError(null);
    try {
      const data = await api.listAdminClasses();
      setClasses(data.items);
    } catch (loadError) {
      setError(errorText(loadError, t, "admin.classes.error"));
    } finally {
      setLoading(false);
    }
  }, [t]);

  useEffect(() => {
    void load();
  }, [load]);

  return (
    <div className="admin-section">
      <div className="admin-toolbar">
        <h2>{t("admin.classes.heading")}</h2>
      </div>

      {error ? (
        <div className="stack">
          <Alert variant="error">{error}</Alert>
          <Button variant="secondary" onClick={() => void load()}>
            {t("common.retry")}
          </Button>
        </div>
      ) : null}

      {loading && classes === null ? <SpinnerBlock label={t("common.loading")} /> : null}

      {!loading && !error && classes && classes.length === 0 ? (
        <EmptyState title={t("admin.classes.empty")} />
      ) : null}

      {classes && classes.length > 0 ? (
        <div
          className="admin-table-wrap"
          role="region"
          aria-label={t("admin.classes.heading")}
          tabIndex={0}
        >
          <table className="admin-table">
            <thead>
              <tr>
                <th scope="col">{t("admin.classes.name")}</th>
                <th scope="col">{t("admin.classes.grade")}</th>
                <th scope="col">{t("admin.classes.owner")}</th>
                <th scope="col">{t("admin.classes.members")}</th>
              </tr>
            </thead>
            <tbody>
              {classes.map((cls) => (
                <tr key={cls.id}>
                  <th scope="row">{cls.name}</th>
                  <td>{cls.grade}</td>
                  <td>{cls.ownerTeacherId || t("admin.classes.noOwner")}</td>
                  <td>{cls.memberCount}</td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      ) : null}
    </div>
  );
}
