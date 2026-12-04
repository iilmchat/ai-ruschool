import { useEffect, useRef, useState } from "react";
import { Link, NavLink, useLocation, useNavigate } from "react-router-dom";
import { ROLE_LABEL_KEYS, useAuth } from "../features/auth";
import { BottomNav } from "../features/navigation";
import { useT, type TranslationKey } from "../shared/i18n";
import { cx } from "../shared/lib/cx";
import { Button, Modal } from "../shared/ui";
import { AppRoutes } from "./routes";
import "./app.css";

const TITLE_BY_PATH: Record<string, TranslationKey> = {
  "/": "home.title",
  "/login": "login.title",
  "/join": "join.title",
  "/register": "register.title",
  "/dashboard": "dashboard.title",
  "/homework": "homework.title",
  "/progress": "progress.title",
  "/teacher": "teacher.title",
  "/admin": "admin.title",
  "/catalog": "catalog.title",
};

function navLinkClass({ isActive }: { isActive: boolean }): string {
  return cx("nav-link", isActive && "nav-link--active");
}

/**
 * Оболочка приложения: skip-link, шапка с навигацией по ролям, main с
 * маршрутами и футер. Фокус после смены маршрута уходит в `main` (SPA-a11y).
 */
export function AppLayout() {
  const t = useT();
  const location = useLocation();
  const navigate = useNavigate();
  const { status, user, logout } = useAuth();
  const [helpOpen, setHelpOpen] = useState(false);
  const [loggingOut, setLoggingOut] = useState(false);
  const previousPath = useRef<string | null>(null);

  const isTeacher = user?.role === "teacher" || user?.role === "admin";
  const isStudent = user?.role === "student";
  const isAuthenticated = status === "authenticated" && user !== null;

  useEffect(() => {
    // На первом рендере не перехватываем фокус: skip-link должен быть
    // первым в Tab-порядке. После SPA-перехода фокус уходит в main.
    const isFirstRender = previousPath.current === null;
    const pathChanged = previousPath.current !== location.pathname;
    previousPath.current = location.pathname;
    if (isFirstRender) {
      return;
    }
    if (pathChanged) {
      document.getElementById("main")?.focus({ preventScroll: true });
      // Новая страница начинается сверху; scrollTo в jsdom не реализован.
      document.documentElement.scrollTop = 0;
      document.body.scrollTop = 0;
    }
  }, [location.pathname]);

  const titleKey: TranslationKey = location.pathname.startsWith("/lesson/")
    ? "lesson.title"
    : location.pathname.startsWith("/courses/")
      ? "catalog.courseTitle"
      : (TITLE_BY_PATH[location.pathname] ?? "app.name");

  useEffect(() => {
    document.title = `${t(titleKey)} · ${t("app.name")}`;
  }, [t, titleKey]);

  const handleLogout = async (): Promise<void> => {
    setLoggingOut(true);
    try {
      // Уходим на публичную страницу до сброса сессии, иначе guard
      // защищённого маршрута успевает увести на /login.
      navigate("/", { replace: true });
      await logout();
    } finally {
      setLoggingOut(false);
    }
  };

  return (
    <div className={cx("app", isStudent && "app--student")}>
      <a className="skip-link" href="#main">
        {t("skip.link")}
      </a>

      <header className="topbar">
        <div className="topbar__inner">
          <Link className="brand" to="/">
            <img
              className="brand__logo"
              src="/brand/logo-icon.svg"
              alt=""
              aria-hidden="true"
              width="28"
              height="28"
            />
            <span className="brand__name">{t("app.name")}</span>
          </Link>

          <nav className="nav" aria-label={t("nav.label")}>
            {isAuthenticated ? (
              <>
                <NavLink to="/dashboard" className={navLinkClass}>
                  {t("nav.dashboard")}
                </NavLink>
                <NavLink to="/catalog" className={navLinkClass}>
                  {t("nav.catalog")}
                </NavLink>
                {user.role === "student" ? (
                  <NavLink to="/homework" className={navLinkClass}>
                    {t("nav.homework")}
                  </NavLink>
                ) : null}
                {isStudent ? (
                  <NavLink to="/progress" className={navLinkClass}>
                    {t("nav.progress")}
                  </NavLink>
                ) : null}
                {isTeacher ? (
                  <NavLink to="/teacher" className={navLinkClass}>
                    {t("nav.teacher")}
                  </NavLink>
                ) : null}
                {user.role === "admin" ? (
                  <NavLink to="/admin" className={navLinkClass}>
                    {t("nav.admin")}
                  </NavLink>
                ) : null}
                <span className="user-chip">
                  <span className="user-chip__name">{user.displayName}</span>
                  <span className="user-chip__role">{t(ROLE_LABEL_KEYS[user.role])}</span>
                </span>
                <Button
                  variant="ghost"
                  className="nav-logout"
                  onClick={() => void handleLogout()}
                  loading={loggingOut}
                >
                  {t("nav.logout")}
                </Button>
              </>
            ) : (
              <>
                <NavLink to="/login" className={navLinkClass}>
                  {t("nav.login")}
                </NavLink>
                <NavLink to="/join" className={navLinkClass}>
                  {t("nav.join")}
                </NavLink>
                <NavLink to="/register" className={navLinkClass}>
                  {t("nav.register")}
                </NavLink>
              </>
            )}
          </nav>
        </div>
      </header>

      <main id="main" className="main" tabIndex={-1}>
        <AppRoutes />
      </main>

      {isStudent ? <BottomNav /> : null}

      <footer className="footer">
        <div className="footer__inner">
          <p className="footer__copy">{t("footer.copyright")}</p>
          <p className="footer__note">{t("footer.note")}</p>
          <Button variant="ghost" onClick={() => setHelpOpen(true)}>
            {t("modal.help.title")}
          </Button>
        </div>
      </footer>

      <Modal
        open={helpOpen}
        title={t("modal.help.title")}
        onClose={() => setHelpOpen(false)}
        footer={<Button onClick={() => setHelpOpen(false)}>{t("common.close")}</Button>}
      >
        <p>{t("modal.help.body")}</p>
      </Modal>
    </div>
  );
}
