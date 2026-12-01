import { BrowserRouter } from "react-router-dom";
import { AuthProvider } from "./features/auth";
import { I18nProvider } from "./shared/i18n";
import { AppLayout } from "./app/AppLayout";

/** Корень SPA: i18n RU, роутер, сессия, оболочка (ADR-007). */
export default function App() {
  return (
    <I18nProvider>
      <BrowserRouter>
        <AuthProvider>
          <AppLayout />
        </AuthProvider>
      </BrowserRouter>
    </I18nProvider>
  );
}
