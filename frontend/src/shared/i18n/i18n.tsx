import { createContext, useContext, type ReactNode } from "react";
import { translate } from "./ru";
import type { Translate } from "./translate";

export type { Translate } from "./translate";

const I18nContext = createContext<Translate>(translate);

/**
 * Провайдер локализации. Сейчас активна только RU (ADR-007), но компоненты
 * получают функцию перевода из контекста — добавление языка не потребует
 * правок экранов.
 */
export function I18nProvider({ children }: { children: ReactNode }) {
  return <I18nContext.Provider value={translate}>{children}</I18nContext.Provider>;
}

/** Функция перевода; вне провайдера безопасно возвращает RU-строки. */
export function useT(): Translate {
  return useContext(I18nContext);
}
