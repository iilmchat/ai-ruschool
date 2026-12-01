import type { ReactNode } from "react";
import { cx } from "../lib/cx";

export type AlertVariant = "info" | "success" | "warning" | "error";

const ICONS: Record<AlertVariant, string> = {
  info: "ℹ",
  success: "✓",
  warning: "!",
  error: "✕",
};

export interface AlertProps {
  variant?: AlertVariant;
  children: ReactNode;
  className?: string;
}

/**
 * Сообщение о состоянии. Ошибки и предупреждения объявляются сразу
 * (`role="alert"`), спокойные сообщения — вежливо (`role="status"`).
 */
export function Alert({ variant = "info", children, className }: AlertProps) {
  const assertive = variant === "error" || variant === "warning";
  return (
    <div
      className={cx("ui-alert", `ui-alert--${variant}`, className)}
      role={assertive ? "alert" : "status"}
      aria-live={assertive ? "assertive" : "polite"}
      aria-atomic="true"
    >
      <span className="ui-alert__icon" aria-hidden="true">
        {ICONS[variant]}
      </span>
      <p className="ui-alert__text">{children}</p>
    </div>
  );
}
