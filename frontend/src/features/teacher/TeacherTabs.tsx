import { useRef, type KeyboardEvent } from "react";
import { useT, type TranslationKey } from "../../shared/i18n";
import { cx } from "../../shared/lib/cx";

export type TeacherTab = "overview" | "assignments" | "review";

interface TeacherTabsProps {
  active: TeacherTab;
  onChange(tab: TeacherTab): void;
  counts: { overview: number; assignments: number; review: number };
}

const TABS: Array<{
  id: TeacherTab;
  label: TranslationKey;
  count: keyof TeacherTabsProps["counts"];
}> = [
  { id: "overview", label: "teacher.tabs.overview", count: "overview" },
  { id: "assignments", label: "teacher.tabs.assignments", count: "assignments" },
  { id: "review", label: "teacher.tabs.review", count: "review" },
];

/** Доступные табы кабинета: стрелки/Home/End, roving tabindex. */
export function TeacherTabs({ active, onChange, counts }: TeacherTabsProps) {
  const t = useT();
  const refs = useRef<Record<TeacherTab, HTMLButtonElement | null>>({
    overview: null,
    assignments: null,
    review: null,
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
    <div className="teacher-tabs" role="tablist" aria-label={t("teacher.tabs.label")}>
      {TABS.map((tab, index) => {
        const selected = active === tab.id;
        return (
          <button
            key={tab.id}
            ref={(node) => {
              refs.current[tab.id] = node;
            }}
            id={`teacher-tab-${tab.id}`}
            type="button"
            role="tab"
            className={cx("teacher-tab", selected && "teacher-tab--active")}
            aria-selected={selected}
            aria-controls={`teacher-panel-${tab.id}`}
            tabIndex={selected ? 0 : -1}
            onClick={() => onChange(tab.id)}
            onKeyDown={(event) => onKeyDown(event, index)}
          >
            <span>{t(tab.label)}</span>
            <span className="teacher-tab__count" aria-hidden="true">
              {counts[tab.count]}
            </span>
          </button>
        );
      })}
    </div>
  );
}
