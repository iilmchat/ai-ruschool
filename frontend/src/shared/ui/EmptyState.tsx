import { useId, type ReactNode } from "react";
import { cx } from "../lib/cx";

interface EmptyStateProps {
  title: string;
  description?: string;
  action?: ReactNode;
  className?: string;
}

/** Доброжелательное пустое состояние с необязательным действием. */
export function EmptyState({ title, description, action, className }: EmptyStateProps) {
  const titleId = useId();
  return (
    <section className={cx("ui-empty", className)} aria-labelledby={titleId}>
      <h2 className="ui-empty__title" id={titleId}>
        {title}
      </h2>
      {description ? <p className="ui-empty__text">{description}</p> : null}
      {action ? <div className="ui-empty__action">{action}</div> : null}
    </section>
  );
}
