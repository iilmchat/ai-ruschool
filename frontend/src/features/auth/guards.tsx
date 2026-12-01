import type { ReactNode } from "react";
import { Navigate, useLocation } from "react-router-dom";
import type { Role } from "../../shared/api";
import { useT } from "../../shared/i18n";
import { SpinnerBlock } from "../../shared/ui";
import { useAuth } from "./AuthProvider";

interface RequireAuthProps {
  children: ReactNode;
  /** Если задано — пускает только эти роли (например, кабинет учителя). */
  roles?: Role[];
}

/** Защищает маршрут: пока сессия проверяется — спиннер, гость — на /login. */
export function RequireAuth({ children, roles }: RequireAuthProps) {
  const { status, user } = useAuth();
  const location = useLocation();
  const t = useT();

  if (status === "loading") {
    return <SpinnerBlock label={t("common.loading")} />;
  }
  if (status === "anonymous" || !user) {
    return <Navigate to="/login" replace state={{ from: location.pathname }} />;
  }
  if (roles && !roles.includes(user.role)) {
    return <Navigate to="/dashboard" replace />;
  }
  return <>{children}</>;
}

/** Публичные экраны (вход/регистрация): уже вошедшего уводим на главную. */
export function PublicOnly({ children }: { children: ReactNode }) {
  const { status } = useAuth();
  if (status === "authenticated") {
    return <Navigate to="/dashboard" replace />;
  }
  return <>{children}</>;
}
