import { useCallback, useEffect, useState, type FormEvent } from "react";
import {
  api,
  type LlmProvider,
  type ProviderKind,
  type ProviderPayload,
} from "../../shared/api";
import { formatDate, useT } from "../../shared/i18n";
import { Alert, Button, EmptyState, Input, Modal, SpinnerBlock, StatusBadge } from "../../shared/ui";
import { errorText } from "../auth/errors";
import {
  extraToJson,
  parseExtraJson,
  PROVIDER_KINDS,
  PROVIDER_KIND_KEYS,
} from "./adminUtils";

interface ProvidersTabProps {
  onChanged(): void;
}

interface ProviderFormProps {
  provider: LlmProvider | null;
  onSaved(provider: LlmProvider): void;
  onCancel(): void;
}

function ProviderForm({ provider, onSaved, onCancel }: ProviderFormProps) {
  const t = useT();
  const [kind, setKind] = useState<ProviderKind>(provider?.kind ?? "openai");
  const [name, setName] = useState(provider?.name ?? "");
  const [baseUrl, setBaseUrl] = useState(provider?.baseUrl ?? "");
  const [model, setModel] = useState(provider?.model ?? "");
  const [apiKey, setApiKey] = useState("");
  const [enabled, setEnabled] = useState(provider?.enabled ?? true);
  const [priority, setPriority] = useState(provider?.priority ?? 100);
  const [budget, setBudget] = useState(provider?.monthlyBudgetRub ?? 0);
  const [tokenLimit, setTokenLimit] = useState(provider?.monthlyTokenLimit ?? 0);
  const [extraText, setExtraText] = useState(extraToJson(provider?.extra ?? {}));
  const [error, setError] = useState<string | null>(null);
  const [saving, setSaving] = useState(false);

  const onSubmit = async (event: FormEvent<HTMLFormElement>): Promise<void> => {
    event.preventDefault();
    setError(null);
    const extra = parseExtraJson(extraText);
    if (!extra.ok) {
      setError(t("admin.providers.extraError"));
      return;
    }
    const payload: ProviderPayload = {
      kind,
      name: name.trim(),
      baseUrl: baseUrl.trim(),
      model: model.trim(),
      enabled,
      priority,
      monthlyBudgetRub: budget,
      monthlyTokenLimit: tokenLimit,
      extra: extra.value,
    };
    if (apiKey.trim()) {
      payload.apiKey = apiKey.trim();
    }
    setSaving(true);
    try {
      const saved = provider
        ? await api.updateAdminProvider(provider.id, payload)
        : await api.createAdminProvider(payload);
      setApiKey("");
      onSaved(saved);
    } catch (saveError) {
      setError(errorText(saveError, t, "admin.providers.saveError"));
    } finally {
      setSaving(false);
    }
  };

  return (
    <form id="admin-provider-form" className="admin-form" onSubmit={(event) => void onSubmit(event)}>
      {error ? <Alert variant="error">{error}</Alert> : null}

      <div className="ui-field">
        <label className="ui-field__label" htmlFor="provider-kind">
          {t("admin.providers.kind")}
        </label>
        <select
          id="provider-kind"
          className="ui-input"
          value={kind}
          onChange={(event) => setKind(event.target.value as ProviderKind)}
        >
          {PROVIDER_KINDS.map((item) => (
            <option key={item} value={item}>
              {t(PROVIDER_KIND_KEYS[item])}
            </option>
          ))}
        </select>
      </div>

      <Input
        label={t("admin.providers.name")}
        value={name}
        onChange={(event) => setName(event.target.value)}
        required
      />
      <Input
        label={t("admin.providers.baseUrl")}
        type="url"
        value={baseUrl}
        onChange={(event) => setBaseUrl(event.target.value)}
        placeholder="https://api.example.com/v1"
        required
      />
      <Input
        label={t("admin.providers.model")}
        value={model}
        onChange={(event) => setModel(event.target.value)}
        required
      />
      <Input
        label={t("admin.providers.key")}
        type="password"
        autoComplete="new-password"
        value={apiKey}
        onChange={(event) => setApiKey(event.target.value)}
        hint={
          provider ? t("admin.providers.keyHintEdit") : t("admin.providers.keyHintNew")
        }
        optional
      />

      <div className="admin-form__row">
        <Input
          label={t("admin.providers.priority")}
          type="number"
          min={0}
          value={priority}
          onChange={(event) => setPriority(Number(event.target.value))}
        />
        <Input
          label={t("admin.providers.budget")}
          type="number"
          min={0}
          value={budget}
          onChange={(event) => setBudget(Number(event.target.value))}
        />
      </div>

      <Input
        label={t("admin.providers.tokens")}
        type="number"
        min={0}
        value={tokenLimit}
        onChange={(event) => setTokenLimit(Number(event.target.value))}
      />

      <div className="ui-field">
        <label className="ui-field__label" htmlFor="provider-extra">
          {t("admin.providers.extraLabel")}
        </label>
        <textarea
          id="provider-extra"
          className="ui-input admin-form__textarea"
          rows={4}
          value={extraText}
          onChange={(event) => setExtraText(event.target.value)}
          aria-describedby="provider-extra-hint"
        />
        <p className="ui-field__hint" id="provider-extra-hint">
          {t("admin.providers.extraHint")}
        </p>
      </div>

      <label className="admin-checkbox">
        <input
          type="checkbox"
          checked={enabled}
          onChange={(event) => setEnabled(event.target.checked)}
        />
        <span>{t("admin.providers.enabled")}</span>
      </label>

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

/** Провайдеры LLM: маска ключа, write-only ротация и soft delete. */
export function ProvidersTab({ onChanged }: ProvidersTabProps) {
  const t = useT();
  const [providers, setProviders] = useState<LlmProvider[] | null>(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);
  const [editing, setEditing] = useState<LlmProvider | "new" | null>(null);
  const [deleting, setDeleting] = useState<LlmProvider | null>(null);
  const [deletingBusy, setDeletingBusy] = useState(false);
  const [deleteError, setDeleteError] = useState<string | null>(null);

  const load = useCallback(async () => {
    setLoading(true);
    setError(null);
    try {
      const data = await api.listAdminProviders();
      setProviders(data.items);
    } catch (loadError) {
      setError(errorText(loadError, t, "admin.providers.error"));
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

  const confirmDelete = async (): Promise<void> => {
    if (!deleting) {
      return;
    }
    setDeletingBusy(true);
    setDeleteError(null);
    try {
      await api.deleteAdminProvider(deleting.id);
      setDeleting(null);
      await load();
      onChanged();
    } catch (deleteFailure) {
      setDeleteError(errorText(deleteFailure, t, "admin.providers.deleteError"));
    } finally {
      setDeletingBusy(false);
    }
  };

  return (
    <div className="admin-section">
      <div className="admin-toolbar">
        <h2>{t("admin.providers.heading")}</h2>
        <Button onClick={() => setEditing("new")}>{t("admin.providers.add")}</Button>
      </div>

      {error ? (
        <div className="stack">
          <Alert variant="error">{error}</Alert>
          <Button variant="secondary" onClick={() => void load()}>
            {t("common.retry")}
          </Button>
        </div>
      ) : null}

      {loading && providers === null ? <SpinnerBlock label={t("common.loading")} /> : null}

      {!loading && !error && providers && providers.length === 0 ? (
        <EmptyState title={t("admin.providers.empty")} />
      ) : null}

      {providers && providers.length > 0 ? (
        <ul className="admin-provider-list">
          {providers.map((provider) => (
            <li key={provider.id} className="admin-provider">
              <div className="admin-provider__head">
                <div>
                  <h3>{provider.name}</h3>
                  <p className="admin-provider__kind">
                    {t(PROVIDER_KIND_KEYS[provider.kind])} · {provider.model}
                  </p>
                </div>
                <StatusBadge variant={provider.enabled ? "success" : "neutral"}>
                  {provider.enabled
                    ? t("admin.providers.statusEnabled")
                    : t("admin.providers.statusDisabled")}
                </StatusBadge>
              </div>

              <dl className="admin-provider__meta">
                <div>
                  <dt>{t("admin.providers.baseUrl")}</dt>
                  <dd>{provider.baseUrl}</dd>
                </div>
                <div>
                  <dt>{t("admin.providers.key")}</dt>
                  <dd>
                    <code>{provider.apiKeyMasked || t("admin.providers.noKey")}</code>
                  </dd>
                </div>
                <div>
                  <dt>{t("admin.providers.priority")}</dt>
                  <dd>{provider.priority}</dd>
                </div>
                <div>
                  <dt>{t("admin.providers.budget")}</dt>
                  <dd>{provider.monthlyBudgetRub}</dd>
                </div>
                <div>
                  <dt>{t("admin.providers.tokens")}</dt>
                  <dd>{provider.monthlyTokenLimit}</dd>
                </div>
                <div>
                  <dt>{t("admin.providers.updated")}</dt>
                  <dd>{formatDate(provider.updatedAt)}</dd>
                </div>
              </dl>

              {Object.keys(provider.extra).length > 0 ? (
                <div className="admin-provider__extra">
                  <h4>{t("admin.providers.extra")}</h4>
                  <dl>
                    {Object.entries(provider.extra).map(([key, value]) => (
                      <div key={key}>
                        <dt>{key}</dt>
                        <dd>{String(value)}</dd>
                      </div>
                    ))}
                  </dl>
                </div>
              ) : null}

              <div className="admin-provider__actions">
                <Button variant="secondary" onClick={() => setEditing(provider)}>
                  {t("admin.providers.edit")}
                </Button>
                <Button
                  variant="danger"
                  disabled={!provider.enabled}
                  onClick={() => {
                    setDeleteError(null);
                    setDeleting(provider);
                  }}
                >
                  {t("admin.providers.delete")}
                </Button>
              </div>
            </li>
          ))}
        </ul>
      ) : null}

      <Modal
        open={editing !== null}
        title={
          editing === "new"
            ? t("admin.providers.formNew")
            : t("admin.providers.formEdit", {
                name: editing?.name ?? "",
              })
        }
        onClose={() => setEditing(null)}
      >
        {editing !== null ? (
          <ProviderForm
            key={editing === "new" ? "new" : editing.id}
            provider={editing === "new" ? null : editing}
            onSaved={onSaved}
            onCancel={() => setEditing(null)}
          />
        ) : null}
      </Modal>

      <Modal
        open={deleting !== null}
        title={t("admin.providers.deleteTitle")}
        onClose={() => setDeleting(null)}
        footer={
          <>
            <Button variant="ghost" onClick={() => setDeleting(null)}>
              {t("common.cancel")}
            </Button>
            <Button variant="danger" loading={deletingBusy} onClick={() => void confirmDelete()}>
              {t("admin.providers.deleteAction")}
            </Button>
          </>
        }
      >
        {deleteError ? <Alert variant="error">{deleteError}</Alert> : null}
        <p>{t("admin.providers.deleteText", { name: deleting?.name ?? "" })}</p>
      </Modal>
    </div>
  );
}
