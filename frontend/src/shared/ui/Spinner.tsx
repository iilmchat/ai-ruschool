import { useT } from "../i18n";
import { cx } from "../lib/cx";

export type SpinnerSize = "sm" | "md" | "lg";

export interface SpinnerProps {
  size?: SpinnerSize;
  /** Текст для скринридера; по умолчанию «Загрузка…». */
  label?: string;
  className?: string;
}

/** Индикатор загрузки с текстовой альтернативой (role="status"). */
export function Spinner({ size = "md", label, className }: SpinnerProps) {
  const t = useT();
  return (
    <span className={cx("ui-spinner", `ui-spinner--${size}`, className)} role="status">
      <span className="visually-hidden">{label ?? t("common.loading")}</span>
    </span>
  );
}

/** Крупный спиннер по центру — для ожидания загрузки страницы. */
export function SpinnerBlock({ label }: { label?: string }) {
  return (
    <div className="ui-spinner-block">
      <Spinner size="lg" label={label} />
    </div>
  );
}
