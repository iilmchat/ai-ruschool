import { forwardRef, type ButtonHTMLAttributes, type ReactNode } from "react";
import { useT } from "../i18n";
import { cx } from "../lib/cx";
import { Spinner } from "./Spinner";

export type ButtonVariant = "primary" | "secondary" | "ghost" | "danger";
export type ButtonSize = "md" | "lg";

export interface ButtonProps extends ButtonHTMLAttributes<HTMLButtonElement> {
  /** Визуальный стиль кнопки. */
  variant?: ButtonVariant;
  /** Размер: `lg` — для главного действия на экране. */
  size?: ButtonSize;
  /** Показывает спиннер и блокирует повторное нажатие. */
  loading?: boolean;
  /** Кнопка на всю ширину контейнера (мобильный сценарий). */
  fullWidth?: boolean;
  children: ReactNode;
}

/**
 * Основная кнопка ui-kit. Тач-цель ≥ 44px, видимый фокус, состояние загрузки
 * объявляется скринридеру через `aria-busy`.
 */
export const Button = forwardRef<HTMLButtonElement, ButtonProps>(function Button(
  {
    variant = "primary",
    size = "md",
    loading = false,
    fullWidth = false,
    className,
    disabled,
    type = "button",
    children,
    ...rest
  },
  ref,
) {
  const t = useT();
  return (
    <button
      ref={ref}
      type={type}
      className={cx(
        "ui-button",
        `ui-button--${variant}`,
        size === "lg" && "ui-button--lg",
        fullWidth && "ui-button--full",
        className,
      )}
      disabled={disabled || loading}
      aria-busy={loading || undefined}
      {...rest}
    >
      {loading ? <Spinner size="sm" label={t("common.loading")} /> : null}
      <span>{children}</span>
    </button>
  );
});
