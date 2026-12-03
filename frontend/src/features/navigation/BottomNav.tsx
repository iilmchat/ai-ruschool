import { NavLink } from "react-router-dom";
import { useT } from "../../shared/i18n";

const ITEMS = [
  { to: "/dashboard", label: "nav.dashboard", icon: "⌂" },
  { to: "/homework", label: "nav.homework", icon: "✓" },
  { to: "/progress", label: "nav.progress", icon: "▰" },
] as const;

/** Нижняя навигация ученика (мобильная, до 720px). */
export function BottomNav() {
  const t = useT();
  return (
    <nav className="bottom-nav" aria-label={t("nav.mobile")}>
      {ITEMS.map((item) => (
        <NavLink key={item.to} to={item.to} className="bottom-nav__link">
          <span className="bottom-nav__icon" aria-hidden="true">
            {item.icon}
          </span>
          <span>{t(item.label)}</span>
        </NavLink>
      ))}
    </nav>
  );
}
