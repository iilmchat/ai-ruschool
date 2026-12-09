import { useCallback, useEffect, useState, type FormEvent } from "react";
import { api, type AdminAuditEntry } from "../../shared/api";
import { useT } from "../../shared/i18n";
import { Alert, Button, EmptyState, Input, SpinnerBlock } from "../../shared/ui";
import { errorText } from "../auth/errors";
import { AUDIT_ACTIONS, safeAuditMeta } from "./adminUtils";

const PAGE_SIZE = 20;

/** Аудит: точные имена action, actorId, пагинация и безопасный meta. */
export function AuditTab() {
  const t = useT();
  const [items, setItems] = useState<AdminAuditEntry[] | null>(null);
  const [total, setTotal] = useState(0);
  const [offset, setOffset] = useState(0);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);
  const [actionDraft, setActionDraft] = useState("");
  const [actorDraft, setActorDraft] = useState("");
  const [action, setAction] = useState("");
  const [actorId, setActorId] = useState("");

  const load = useCallback(async () => {
    setLoading(true);
    setError(null);
    try {
      const data = await api.listAdminAudit({
        action: action || undefined,
        actorId: actorId || undefined,
        limit: PAGE_SIZE,
        offset,
      });
      setItems(data.items);
      setTotal(data.total);
    } catch (loadError) {
      setError(errorText(loadError, t, "admin.audit.error"));
    } finally {
      setLoading(false);
    }
  }, [action, actorId, offset, t]);

  useEffect(() => {
    void load();
  }, [load]);

  const apply = (event: FormEvent<HTMLFormElement>): void => {
    event.preventDefault();
    setOffset(0);
    setAction(actionDraft);
    setActorId(actorDraft.trim());
  };

  const reset = (): void => {
    setActionDraft("");
    setActorDraft("");
    setAction("");
    setActorId("");
    setOffset(0);
  };

  const from = total === 0 ? 0 : offset + 1;
  const to = offset + (items?.length ?? 0);

  return (
    <div className="admin-section">
      <div className="admin-toolbar">
        <h2>{t("admin.audit.heading")}</h2>
      </div>

      <form className="admin-filters admin-filters--audit" onSubmit={apply}>
        <div className="ui-field admin-filters__action">
          <label className="ui-field__label" htmlFor="admin-audit-action">
            {t("admin.audit.action")}
          </label>
          <select
            id="admin-audit-action"
            className="ui-input"
            value={actionDraft}
            onChange={(event) => setActionDraft(event.target.value)}
          >
            <option value="">{t("admin.audit.actionAll")}</option>
            {AUDIT_ACTIONS.map((item) => (
              <option key={item} value={item}>
                {item}
              </option>
            ))}
          </select>
        </div>
        <Input
          label={t("admin.audit.actor")}
          value={actorDraft}
          onChange={(event) => setActorDraft(event.target.value)}
          placeholder="u-admin"
        />
        <div className="admin-filters__actions">
          <Button type="submit" variant="secondary">
            {t("admin.audit.apply")}
          </Button>
          <Button type="button" variant="ghost" onClick={reset}>
            {t("admin.audit.reset")}
          </Button>
        </div>
      </form>

      {error ? (
        <div className="stack">
          <Alert variant="error">{error}</Alert>
          <Button variant="secondary" onClick={() => void load()}>
            {t("common.retry")}
          </Button>
        </div>
      ) : null}

      {loading && items === null ? <SpinnerBlock label={t("common.loading")} /> : null}

      {!loading && !error && items && items.length === 0 ? (
        <EmptyState title={t("admin.audit.empty")} />
      ) : null}

      {items && items.length > 0 ? (
        <>
          <div
            className="admin-table-wrap"
            role="region"
            aria-label={t("admin.audit.heading")}
            tabIndex={0}
          >
            <table className="admin-table">
              <thead>
                <tr>
                  <th scope="col">{t("admin.audit.at")}</th>
                  <th scope="col">{t("admin.audit.actor")}</th>
                  <th scope="col">{t("admin.audit.action")}</th>
                  <th scope="col">{t("admin.audit.target")}</th>
                  <th scope="col">{t("admin.audit.meta")}</th>
                </tr>
              </thead>
              <tbody>
                {items.map((entry) => (
                  <tr key={entry.id}>
                    <td>{new Date(entry.at).toLocaleString("ru-RU")}</td>
                    <td>{entry.actorId}</td>
                    <td>
                      <code>{entry.action}</code>
                    </td>
                    <td>{entry.target}</td>
                    <td>
                      <details className="admin-audit-meta">
                        <summary>{t("admin.audit.meta")}</summary>
                        <pre>{JSON.stringify(safeAuditMeta(entry.meta), null, 2)}</pre>
                      </details>
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>

          <div className="admin-pagination">
            <p>
              {t("admin.audit.pagination", { from, to, total })}
            </p>
            <div className="admin-pagination__actions">
              <Button
                variant="secondary"
                disabled={offset === 0}
                onClick={() => setOffset(Math.max(0, offset - PAGE_SIZE))}
              >
                {t("admin.audit.prev")}
              </Button>
              <Button
                variant="secondary"
                disabled={to >= total}
                onClick={() => setOffset(offset + PAGE_SIZE)}
              >
                {t("admin.audit.next")}
              </Button>
            </div>
          </div>
        </>
      ) : null}
    </div>
  );
}
