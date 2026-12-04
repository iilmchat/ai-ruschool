import { useCallback, useEffect, useState, type FormEvent } from "react";
import {
  api,
  type AdminUser,
  type Role,
} from "../../shared/api";
import { formatDate, useT } from "../../shared/i18n";
import { Alert, Button, EmptyState, Input, Modal, SpinnerBlock, StatusBadge } from "../../shared/ui";
import { errorText } from "../auth/errors";
import { ROLE_LABEL_KEYS } from "../auth";
import { useAuth } from "../auth/AuthProvider";
import { ADMIN_ROLES } from "./adminUtils";

type PendingAction =
  | { type: "role"; user: AdminUser; role: Role }
  | { type: "active"; user: AdminUser; active: boolean };

interface UsersTabProps {
  onChanged(): void;
}

/** Пользователи: поиск, роль, активность и self-protection. */
export function UsersTab({ onChanged }: UsersTabProps) {
  const t = useT();
  const { user: currentUser } = useAuth();
  const [users, setUsers] = useState<AdminUser[] | null>(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);
  const [actionError, setActionError] = useState<string | null>(null);
  const [query, setQuery] = useState("");
  const [appliedQuery, setAppliedQuery] = useState("");
  const [roleFilter, setRoleFilter] = useState<Role | "all">("all");
  const [roleDraft, setRoleDraft] = useState<Record<string, Role>>({});
  const [pending, setPending] = useState<PendingAction | null>(null);
  const [saving, setSaving] = useState(false);

  const load = useCallback(async () => {
    setLoading(true);
    setError(null);
    try {
      const data = await api.listAdminUsers({
        q: appliedQuery || undefined,
        role: roleFilter === "all" ? undefined : roleFilter,
        limit: 100,
      });
      setUsers(data.items);
    } catch (loadError) {
      setError(errorText(loadError, t, "admin.users.error"));
    } finally {
      setLoading(false);
    }
  }, [appliedQuery, roleFilter, t]);

  useEffect(() => {
    void load();
  }, [load]);

  const onSubmit = (event: FormEvent<HTMLFormElement>): void => {
    event.preventDefault();
    setAppliedQuery(query.trim());
  };

  const reset = (): void => {
    setQuery("");
    setAppliedQuery("");
    setRoleFilter("all");
  };

  const confirmAction = async (): Promise<void> => {
    if (!pending) {
      return;
    }
    setSaving(true);
    setActionError(null);
    try {
      await api.updateAdminUser(
        pending.user.id,
        pending.type === "role"
          ? { role: pending.role }
          : { isActive: pending.active },
      );
      setPending(null);
      setRoleDraft({});
      await load();
      onChanged();
    } catch (updateError) {
      setActionError(errorText(updateError, t, "admin.users.actionError"));
      setPending(null);
    } finally {
      setSaving(false);
    }
  };

  const dialogTitle =
    pending?.type === "role"
      ? t("admin.users.confirmRoleTitle")
      : t("admin.users.confirmActiveTitle");

  return (
    <div className="admin-section">
      <div className="admin-toolbar">
        <h2>{t("admin.users.heading")}</h2>
        <form className="admin-filters" onSubmit={onSubmit}>
          <Input
            label={t("admin.users.search")}
            placeholder={t("admin.users.searchPlaceholder")}
            value={query}
            onChange={(event) => setQuery(event.target.value)}
          />
          <div className="ui-field admin-filters__role">
            <label className="ui-field__label" htmlFor="admin-users-role">
              {t("admin.users.role")}
            </label>
            <select
              id="admin-users-role"
              className="ui-input"
              value={roleFilter}
              onChange={(event) => setRoleFilter(event.target.value as Role | "all")}
            >
              <option value="all">{t("admin.users.roleAll")}</option>
              {ADMIN_ROLES.map((role) => (
                <option key={role} value={role}>
                  {t(ROLE_LABEL_KEYS[role])}
                </option>
              ))}
            </select>
          </div>
          <div className="admin-filters__actions">
            <Button type="submit" variant="secondary">
              {t("admin.users.apply")}
            </Button>
            <Button type="button" variant="ghost" onClick={reset}>
              {t("admin.users.reset")}
            </Button>
          </div>
        </form>
      </div>

      {actionError ? <Alert variant="error">{actionError}</Alert> : null}

      {error ? (
        <div className="stack">
          <Alert variant="error">{error}</Alert>
          <Button variant="secondary" onClick={() => void load()}>
            {t("common.retry")}
          </Button>
        </div>
      ) : null}

      {loading && users === null ? <SpinnerBlock label={t("common.loading")} /> : null}

      {!loading && !error && users && users.length === 0 ? (
        <EmptyState title={t("admin.users.empty")} />
      ) : null}

      {users && users.length > 0 ? (
        <div className="admin-table-wrap" role="region" aria-label={t("admin.users.heading")} tabIndex={0}>
          <table className="admin-table">
            <thead>
              <tr>
                <th scope="col">{t("admin.users.role")}</th>
                <th scope="col">{t("admin.users.name")}</th>
                <th scope="col">{t("admin.users.email")}</th>
                <th scope="col">{t("admin.users.active")}</th>
                <th scope="col">{t("admin.users.created")}</th>
                <th scope="col">{t("admin.users.actions")}</th>
              </tr>
            </thead>
            <tbody>
              {users.map((user) => {
                const isSelf = user.id === currentUser?.id;
                const draftRole = roleDraft[user.id] ?? user.role;
                return (
                  <tr key={user.id} className={isSelf ? "admin-row--self" : undefined}>
                    <td>
                      <span>{t(ROLE_LABEL_KEYS[user.role])}</span>
                    </td>
                    <td>{user.displayName}</td>
                    <td className="admin-table__contact">{user.email ?? user.login ?? "—"}</td>
                    <td>
                      <StatusBadge variant={user.isActive ? "success" : "neutral"}>
                        {user.isActive
                          ? t("admin.users.active")
                          : t("admin.users.inactive")}
                      </StatusBadge>
                    </td>
                    <td>{formatDate(user.createdAt)}</td>
                    <td>
                      {isSelf ? (
                        <div className="admin-row-actions">
                          <select
                            className="ui-input admin-row-actions__select"
                            aria-label={`${t("admin.users.role")}: ${user.displayName}`}
                            value={user.role}
                            disabled
                          >
                            {ADMIN_ROLES.map((role) => (
                              <option key={role} value={role}>
                                {t(ROLE_LABEL_KEYS[role])}
                              </option>
                            ))}
                          </select>
                          <Button variant="secondary" disabled>
                            {t("admin.users.changeRole")}
                          </Button>
                          <Button variant="danger" disabled>
                            {t("admin.users.deactivate")}
                          </Button>
                          <span className="admin-hint">{t("admin.users.selfHint")}</span>
                        </div>
                      ) : (
                        <div className="admin-row-actions">
                          <select
                            className="ui-input admin-row-actions__select"
                            aria-label={`${t("admin.users.role")}: ${user.displayName}`}
                            value={draftRole}
                            onChange={(event) =>
                              setRoleDraft((current) => ({
                                ...current,
                                [user.id]: event.target.value as Role,
                              }))
                            }
                          >
                            {ADMIN_ROLES.map((role) => (
                              <option key={role} value={role}>
                                {t(ROLE_LABEL_KEYS[role])}
                              </option>
                            ))}
                          </select>
                          <Button
                            variant="secondary"
                            disabled={draftRole === user.role}
                            onClick={() =>
                              setPending({ type: "role", user, role: draftRole })
                            }
                          >
                            {t("admin.users.changeRole")}
                          </Button>
                          <Button
                            variant={user.isActive ? "danger" : "secondary"}
                            onClick={() =>
                              setPending({
                                type: "active",
                                user,
                                active: !user.isActive,
                              })
                            }
                          >
                            {user.isActive
                              ? t("admin.users.deactivate")
                              : t("admin.users.activate")}
                          </Button>
                        </div>
                      )}
                    </td>
                  </tr>
                );
              })}
            </tbody>
          </table>
        </div>
      ) : null}

      <Modal
        open={pending !== null}
        title={dialogTitle}
        onClose={() => setPending(null)}
        footer={
          <>
            <Button variant="ghost" onClick={() => setPending(null)}>
              {t("common.cancel")}
            </Button>
            <Button
              variant={pending?.type === "active" && !pending.active ? "danger" : "primary"}
              loading={saving}
              onClick={() => void confirmAction()}
            >
              {t("common.confirm")}
            </Button>
          </>
        }
      >
        {pending?.type === "role" ? (
          <p>
            {t("admin.users.confirmRoleText", {
              name: pending.user.displayName,
              role: t(ROLE_LABEL_KEYS[pending.role]),
            })}
          </p>
        ) : null}
        {pending?.type === "active" ? (
          <p>
            {t("admin.users.confirmActiveText", {
              name: pending.user.displayName,
              state: pending.active
                ? t("admin.users.activeOn")
                : t("admin.users.activeOff"),
            })}
          </p>
        ) : null}
      </Modal>
    </div>
  );
}
