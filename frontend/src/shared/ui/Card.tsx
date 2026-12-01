import { useId, type ReactNode } from "react";
import { cx } from "../lib/cx";

export interface CardProps {
  /** Заголовок карточки (h2). Без него карточка не получает aria-labelledby. */
  title?: string;
  children: ReactNode;
  /** Кнопки/ссылки под содержимым. */
  actions?: ReactNode;
  className?: string;
}

/** Карточка-контейнер контента: ровные отступы, мягкая тень, семантический section. */
export function Card({ title, children, actions, className }: CardProps) {
  const titleId = useId();
  return (
    <section
      className={cx("ui-card", className)}
      aria-labelledby={title ? titleId : undefined}
    >
      {title ? (
        <h2 className="ui-card__title" id={titleId}>
          {title}
        </h2>
      ) : null}
      <div className="ui-card__body">{children}</div>
      {actions ? <div className="ui-card__actions">{actions}</div> : null}
    </section>
  );
}
