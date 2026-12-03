import type { ReactNode } from "react";
import { cx } from "../lib/cx";

export type StatusBadgeVariant = "success" | "warning" | "danger" | "info" | "neutral";

interface StatusBadgeProps {
  variant?: StatusBadgeVariant;
  children: ReactNode;
  className?: string;
}

/** Компактный статус-бейдж на токенах бренда (light/dark). */
export function StatusBadge({ variant = "neutral", children, className }: StatusBadgeProps) {
  return (
    <span className={cx("ui-status", `ui-status--${variant}`, className)}>{children}</span>
  );
}
