import { useCallback, useEffect, useState } from "react";
import { api } from "../../shared/api";
import { useT } from "../../shared/i18n";
import { AdminTabs, type AdminTab } from "./AdminTabs";
import { AuditTab } from "./AuditTab";
import { ClassesTab } from "./ClassesTab";
import { ProvidersTab } from "./ProvidersTab";
import { QuotasTab } from "./QuotasTab";
import { UsersTab } from "./UsersTab";
import "./admin.css";

/** Админ-панель S-19b: пять разделов, доступ только роли admin. */
export function AdminPage() {
  const t = useT();
  const [activeTab, setActiveTab] = useState<AdminTab>("users");
  const [counts, setCounts] = useState<Partial<Record<AdminTab, number>>>({});

  const loadCounts = useCallback(async () => {
    const [users, classes, providers, quotas, audit] = await Promise.allSettled([
      api.listAdminUsers({ limit: 1 }),
      api.listAdminClasses(),
      api.listAdminProviders(),
      api.listAdminQuotas(),
      api.listAdminAudit({ limit: 1 }),
    ]);
    setCounts({
      users: users.status === "fulfilled" ? users.value.total : undefined,
      classes: classes.status === "fulfilled" ? classes.value.total : undefined,
      providers: providers.status === "fulfilled" ? providers.value.total : undefined,
      quotas: quotas.status === "fulfilled" ? quotas.value.total : undefined,
      audit: audit.status === "fulfilled" ? audit.value.total : undefined,
    });
  }, []);

  useEffect(() => {
    void loadCounts();
  }, [loadCounts]);

  return (
    <section className="admin-page">
      <header className="page-header">
        <h1>{t("admin.title")}</h1>
        <p className="page-subtitle">{t("admin.subtitle")}</p>
      </header>

      <AdminTabs active={activeTab} onChange={setActiveTab} counts={counts} />

      <div
        id="admin-panel-users"
        role="tabpanel"
        aria-labelledby="admin-tab-users"
        className="admin-panel"
        hidden={activeTab !== "users"}
      >
        {activeTab === "users" ? <UsersTab onChanged={loadCounts} /> : null}
      </div>

      <div
        id="admin-panel-classes"
        role="tabpanel"
        aria-labelledby="admin-tab-classes"
        className="admin-panel"
        hidden={activeTab !== "classes"}
      >
        {activeTab === "classes" ? <ClassesTab /> : null}
      </div>

      <div
        id="admin-panel-providers"
        role="tabpanel"
        aria-labelledby="admin-tab-providers"
        className="admin-panel"
        hidden={activeTab !== "providers"}
      >
        {activeTab === "providers" ? <ProvidersTab onChanged={loadCounts} /> : null}
      </div>

      <div
        id="admin-panel-quotas"
        role="tabpanel"
        aria-labelledby="admin-tab-quotas"
        className="admin-panel"
        hidden={activeTab !== "quotas"}
      >
        {activeTab === "quotas" ? <QuotasTab onChanged={loadCounts} /> : null}
      </div>

      <div
        id="admin-panel-audit"
        role="tabpanel"
        aria-labelledby="admin-tab-audit"
        className="admin-panel"
        hidden={activeTab !== "audit"}
      >
        {activeTab === "audit" ? <AuditTab /> : null}
      </div>
    </section>
  );
}
