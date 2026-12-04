import { lazy, Suspense, type ComponentType } from "react";
import { Route, Routes } from "react-router-dom";
import { RequireAuth } from "../features/auth";
import { useT } from "../shared/i18n";
import { SpinnerBlock } from "../shared/ui";

/**
 * Ленивые маршруты (S-11a): каждая страница — отдельный чанк, поэтому
 * начальный бандл не тянет кабинет/плеер. Suspense показывает скелет.
 */
function lazyPage<T extends Record<string, ComponentType>>(
  loader: () => Promise<T>,
  name: keyof T,
) {
  return lazy(async () => {
    const module = await loader();
    return { default: module[name] };
  });
}

const LandingPage = lazyPage(() => import("../pages/LandingPage"), "LandingPage");
const LoginPage = lazyPage(() => import("../pages/LoginPage"), "LoginPage");
const JoinPage = lazyPage(() => import("../pages/JoinPage"), "JoinPage");
const RegisterPage = lazyPage(() => import("../pages/RegisterPage"), "RegisterPage");
const DashboardPage = lazyPage(() => import("../pages/DashboardPage"), "DashboardPage");
const LessonPage = lazyPage(() => import("../pages/LessonPage"), "LessonPage");
const HomeworkPage = lazyPage(() => import("../pages/HomeworkPage"), "HomeworkPage");
const ProgressPage = lazyPage(() => import("../pages/ProgressPage"), "ProgressPage");
const TeacherPage = lazyPage(() => import("../pages/TeacherPage"), "TeacherPage");
const CatalogPage = lazyPage(() => import("../pages/CatalogPage"), "CatalogPage");
const CoursePage = lazyPage(() => import("../pages/CoursePage"), "CoursePage");
const AdminPage = lazyPage(() => import("../pages/AdminPage"), "AdminPage");
const NotFoundPage = lazyPage(() => import("../pages/NotFoundPage"), "NotFoundPage");

/** Маршруты MVP: публичные auth-экраны и защищённые разделы. */
export function AppRoutes() {
  const t = useT();
  return (
    <Suspense fallback={<SpinnerBlock label={t("common.loading")} />}>
      <Routes>
        <Route path="/" element={<LandingPage />} />
        <Route path="/login" element={<LoginPage />} />
        <Route path="/join" element={<JoinPage />} />
        <Route path="/register" element={<RegisterPage />} />

        <Route
          path="/dashboard"
          element={
            <RequireAuth>
              <DashboardPage />
            </RequireAuth>
          }
        />
        <Route
          path="/lesson/:id"
          element={
            <RequireAuth>
              <LessonPage />
            </RequireAuth>
          }
        />
        <Route
          path="/homework"
          element={
            <RequireAuth>
              <HomeworkPage />
            </RequireAuth>
          }
        />
        <Route
          path="/progress"
          element={
            <RequireAuth roles={["student"]}>
              <ProgressPage />
            </RequireAuth>
          }
        />
        <Route
          path="/catalog"
          element={
            <RequireAuth>
              <CatalogPage />
            </RequireAuth>
          }
        />
        <Route
          path="/courses/:courseId"
          element={
            <RequireAuth>
              <CoursePage />
            </RequireAuth>
          }
        />
        <Route
          path="/teacher"
          element={
            <RequireAuth roles={["teacher", "admin"]}>
              <TeacherPage />
            </RequireAuth>
          }
        />
        <Route
          path="/admin"
          element={
            <RequireAuth roles={["admin"]}>
              <AdminPage />
            </RequireAuth>
          }
        />

        <Route path="*" element={<NotFoundPage />} />
      </Routes>
    </Suspense>
  );
}
