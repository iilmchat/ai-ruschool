import { useRef, type KeyboardEvent } from "react";
import { useT, type TranslationKey } from "../../shared/i18n";
import { cx } from "../../shared/lib/cx";

export type AdminTab = "users" | "classes" | "providers" | "quotas" | "audit";

interface AdminTabsProps {
  active: AdminTab;
  onChange(tab: AdminTab): void;
  counts: Partial<Record<AdminTab, number>>;
}

const TABS: Array<{ id: AdminTab; label: TranslationKey }> = [
  { id: "users", label: "admin.tabs.users" },
  { id: "classes", label: "admin.tabs.classes" },
  { id: "providers", label: "admin.tabs.providers" },
  { id: "quotas", label: "admin.tabs.quotas" },
  { id: "audit", label: "admin.tabs.audit" },
];

/** Доступные табы админки: стрелки/Home/End и roving tabindex. */
export function AdminTabs({ active, onChange, counts }: AdminTabsProps) {
  const t = useT();
  const refs = useRef<Record<AdminTab, HTMLButtonElement | null>>({
    users: null,
    classes: null,
    providers: null,
    quotas: null,
    audit: null,
  });

  const focusTab = (index: number): void => {
    const tab = TABS[(index + TABS.length) % TABS.length];
    onChange(tab.id);
    refs.current[tab.id]?.focus();
  };

  const onKeyDown = (event: KeyboardEvent<HTMLButtonElement>, index: number): void => {
    if (event.key === "ArrowRight" || event.key === "ArrowDown") {
      event.preventDefault();
      focusTab(index + 1);
    } else if (event.key === "ArrowLeft" || event.key === "ArrowUp") {
      event.preventDefault();
      focusTab(index - 1);
    } else if (event.key === "Home") {
      event.preventDefault();
      focusTab(0);
    } else if (event.key === "End") {
      event.preventDefault();
      focusTab(TABS.length - 1);
    }
  };

  return (
    <div className="admin-tabs" role="tablist" aria-label={t("admin.tabs.label")}>
      {TABS.map((tab, index) => {
        const selected = active === tab.id;
        const count = counts[tab.id];
        return (
          <button
            key={tab.id}
            ref={(node) => {
              refs.current[tab.id] = node;
            }}
            id={`admin-tab-${tab.id}`}
            type="button"
            role="tab"
            className={cx("admin-tab", selected && "admin-tab--active")}
            aria-selected={selected}
            aria-controls={`admin-panel-${tab.id}`}
            tabIndex={selected ? 0 : -1}
            onClick={() => onChange(tab.id)}
            onKeyDown={(event) => onKeyDown(event, index)}
          >
            <span>{t(tab.label)}</span>
            {typeof count === "number" ? (
              <span className="admin-tab__count" aria-hidden="true">
                {count}
              </span>
            ) : null}
          </button>
        );
      })}
    </div>
  );
}
