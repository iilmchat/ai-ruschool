import type { ReactNode } from "react";
import { cx } from "../lib/cx";

export type StatusBadgeVariant = "success" | "warning" | "danger" | "info" | "neutral";

interface StatusBadgeProps {
  variant?: StatusBadgeVariant;
  children: ReactNode;
  /** Tooltip и доступное уточнение (например, порог освоения). */
  label?: string;
  className?: string;
}

/** Компактный статус-бейдж на токенах бренда (light/dark). */
export function StatusBadge({ variant = "neutral", children, label, className }: StatusBadgeProps) {
  return (
    <span
      className={cx("ui-status", `ui-status--${variant}`, className)}
      title={label}
      aria-label={label}
    >
      {children}
    </span>
  );
}
