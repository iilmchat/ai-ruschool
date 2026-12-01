import type { ReactNode } from "react";
import { Card } from "../../shared/ui";

interface AuthPageProps {
  title: string;
  subtitle: string;
  children: ReactNode;
  /** Дополнительные ссылки/подсказки под карточкой. */
  footer?: ReactNode;
  /** Демо-подсказка для мок-режима. */
  demo?: ReactNode;
}

/** Единый каркас auth-экранов: заголовок, карточка формы, ссылки. */
export function AuthPage({ title, subtitle, children, footer, demo }: AuthPageProps) {
  return (
    <section className="auth-page">
      <header className="auth-page__intro">
        <h1>{title}</h1>
        <p className="page-subtitle">{subtitle}</p>
      </header>
      <Card>{children}</Card>
      {demo ? <div className="auth-page__demo">{demo}</div> : null}
      {footer ? <div className="auth-page__footer">{footer}</div> : null}
    </section>
  );
}
