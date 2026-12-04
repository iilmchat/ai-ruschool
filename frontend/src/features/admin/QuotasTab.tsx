import { useCallback, useEffect, useState, type FormEvent } from "react";
import { api, type ProviderQuota, type QuotaList } from "../../shared/api";
import { formatDate, useT } from "../../shared/i18n";
import {
  Alert,
  Button,
  EmptyState,
  Input,
  Modal,
  ProgressBar,
  SpinnerBlock,
  StatusBadge,
} from "../../shared/ui";
import { errorText } from "../auth/errors";
import { formatNumber, isQuotaWarning, quotaPercent } from "./adminUtils";

interface QuotasTabProps {
  onChanged(): void;
}

interface QuotaFormProps {
  quota: ProviderQuota;
  onSaved(): void;
  onCancel(): void;
}

function QuotaForm({ quota, onSaved, onCancel }: QuotaFormProps) {
  const t = useT();
  const [budget, setBudget] = useState(quota.budgetLimitRub);
  const [tokens, setTokens] = useState(quota.tokenLimit);
  const [error, setError] = useState<string | null>(null);
  const [saving, setSaving] = useState(false);

  const onSubmit = async (event: FormEvent<HTMLFormElement>): Promise<void> => {
    event.preventDefault();
    setError(null);
    setSaving(true);
    try {
      await api.updateAdminQuota(quota.providerId, {
        monthlyBudgetRub: budget,
        monthlyTokenLimit: tokens,
      });
      onSaved();
    } catch (saveError) {
      setError(errorText(saveError, t, "admin.quotas.saveError"));
    } finally {
      setSaving(false);
    }
  };

  return (
    <form className="admin-form" onSubmit={(event) => void onSubmit(event)}>
      {error ? <Alert variant="error">{error}</Alert> : null}
      <Input
        label={t("admin.quotas.budgetField")}
        type="number"
        min={0}
        value={budget}
        onChange={(event) => setBudget(Number(event.target.value))}
      />
      <Input
        label={t("admin.quotas.tokenField")}
        type="number"
        min={0}
        value={tokens}
        onChange={(event) => setTokens(Number(event.target.value))}
      />
      <div className="admin-form__actions">
        <Button variant="ghost" onClick={onCancel}>
          {t("common.cancel")}
        </Button>
        <Button type="submit" loading={saving}>
          {t("common.save")}
        </Button>
      </div>
    </form>
  );
}

/** Квоты: расход, остатки, прогресс-бары и предупреждение >80 %. */
export function QuotasTab({ onChanged }: QuotasTabProps) {
  const t = useT();
  const [data, setData] = useState<QuotaList | null>(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);
  const [editing, setEditing] = useState<ProviderQuota | null>(null);

  const load = useCallback(async () => {
    setLoading(true);
    setError(null);
    try {
      setData(await api.listAdminQuotas());
    } catch (loadError) {
      setError(errorText(loadError, t, "admin.quotas.error"));
    } finally {
      setLoading(false);
    }
  }, [t]);

  useEffect(() => {
    void load();
  }, [load]);

  const onSaved = (): void => {
    setEditing(null);
    void load();
    onChanged();
  };

  return (
    <div className="admin-section">
      <div className="admin-toolbar">
        <h2>{t("admin.quotas.heading")}</h2>
        {data ? (
          <p className="admin-muted">{t("admin.quotas.period", { date: formatDate(data.periodStart) })}</p>
        ) : null}
      </div>

      {error ? (
        <div className="stack">
          <Alert variant="error">{error}</Alert>
          <Button variant="secondary" onClick={() => void load()}>
            {t("common.retry")}
          </Button>
        </div>
      ) : null}

      {loading && data === null ? <SpinnerBlock label={t("common.loading")} /> : null}

      {!loading && !error && data && data.items.length === 0 ? (
        <EmptyState title={t("admin.quotas.empty")} />
      ) : null}

      {data && data.items.length > 0 ? (
        <ul className="admin-quota-list">
          {data.items.map((quota) => {
            const budgetPercent = quotaPercent(quota.costRub, quota.budgetLimitRub);
            const tokenPercent = quotaPercent(quota.tokensTotal, quota.tokenLimit);
            const warning = isQuotaWarning(budgetPercent) || isQuotaWarning(tokenPercent);
            return (
              <li key={quota.providerId} className="admin-quota">
                <div className="admin-quota__head">
                  <h3>{quota.providerName}</h3>
                  {quota.overBudget ? (
                    <StatusBadge variant="danger">{t("admin.quotas.overBudget")}</StatusBadge>
                  ) : warning ? (
                    <StatusBadge variant="warning">{t("admin.quotas.warning")}</StatusBadge>
                  ) : (
                    <StatusBadge variant="success">OK</StatusBadge>
                  )}
                </div>

                <dl className="admin-quota__stats">
                  <div>
                    <dt>{t("admin.quotas.tokensIn")}</dt>
                    <dd>{formatNumber(quota.tokensIn)}</dd>
                  </div>
                  <div>
                    <dt>{t("admin.quotas.tokensOut")}</dt>
                    <dd>{formatNumber(quota.tokensOut)}</dd>
                  </div>
                  <div>
                    <dt>{t("admin.quotas.tokensTotal")}</dt>
                    <dd>{formatNumber(quota.tokensTotal)}</dd>
                  </div>
                  <div>
                    <dt>{t("admin.quotas.calls")}</dt>
                    <dd>{formatNumber(quota.calls)}</dd>
                  </div>
                  <div>
                    <dt>{t("admin.quotas.cost")}</dt>
                    <dd>{formatNumber(quota.costRub)}</dd>
                  </div>
                </dl>

                <div className="admin-quota__limits">
                  <div>
                    <p>
                      {t("admin.quotas.budgetLimit")}:{" "}
                      {quota.budgetLimitRub > 0
                        ? `${formatNumber(quota.budgetLimitRub)} ₽`
                        : t("admin.quotas.noLimit")}
                      {" · "}
                      {t("admin.quotas.budgetRemaining")}:{" "}
                      {formatNumber(quota.budgetRemainingRub)} ₽
                    </p>
                    {budgetPercent !== null ? (
                      <>
                        <ProgressBar
                          value={budgetPercent}
                          label={t("admin.quotas.budgetBar", {
                            name: quota.providerName,
                          })}
                          valueText={t("admin.quotas.percent", {
                            percent: budgetPercent,
                          })}
                        />
                        <p className="admin-quota__percent">
                          {t("admin.quotas.percent", { percent: budgetPercent })}
                          {isQuotaWarning(budgetPercent)
                            ? ` · ${t("admin.quotas.warning")}`
                            : ""}
                        </p>
                      </>
                    ) : null}
                  </div>

                  <div>
                    <p>
                      {t("admin.quotas.tokenLimit")}:{" "}
                      {quota.tokenLimit > 0
                        ? formatNumber(quota.tokenLimit)
                        : t("admin.quotas.noLimit")}
                      {" · "}
                      {t("admin.quotas.tokensRemaining")}:{" "}
                      {formatNumber(quota.tokensRemaining)}
                    </p>
                    {tokenPercent !== null ? (
                      <>
                        <ProgressBar
                          value={tokenPercent}
                          label={t("admin.quotas.tokenBar", {
                            name: quota.providerName,
                          })}
                          valueText={t("admin.quotas.percent", {
                            percent: tokenPercent,
                          })}
                        />
                        <p className="admin-quota__percent">
                          {t("admin.quotas.percent", { percent: tokenPercent })}
                          {isQuotaWarning(tokenPercent)
                            ? ` · ${t("admin.quotas.warning")}`
                            : ""}
                        </p>
                      </>
                    ) : null}
                  </div>
                </div>

                <div className="admin-quota__actions">
                  <Button variant="secondary" onClick={() => setEditing(quota)}>
                    {t("admin.quotas.editLimits")}
                  </Button>
                </div>
              </li>
            );
          })}
        </ul>
      ) : null}

      <Modal
        open={editing !== null}
        title={t("admin.quotas.formTitle", { name: editing?.providerName ?? "" })}
        onClose={() => setEditing(null)}
      >
        {editing ? (
          <QuotaForm
            key={editing.providerId}
            quota={editing}
            onSaved={onSaved}
            onCancel={() => setEditing(null)}
          />
        ) : null}
      </Modal>
    </div>
  );
}
