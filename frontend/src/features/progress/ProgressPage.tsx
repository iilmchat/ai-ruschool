import { useCallback, useEffect, useMemo, useState } from "react";
import { Link } from "react-router-dom";
import { api, isApiError, type Progress, type ProgressItem } from "../../shared/api";
import { formatDate, useT } from "../../shared/i18n";
import {
  Button,
  EmptyState,
  MathText,
  ProgressBar,
  SpinnerBlock,
  StatusBadge,
} from "../../shared/ui";
import { plainMathText } from "../../shared/lib/plainMath";
import { errorText } from "../auth/errors";
import {
  filterProgress,
  isMastered,
  sortByRecentActivity,
  summarizeProgress,
  type ProgressFilter,
} from "./progressUtils";
import "./progress.css";

type PageState =
  | { status: "loading" }
  | { status: "error"; message: string }
  | { status: "ready"; progress: Progress };

const FILTERS: Array<{
  id: ProgressFilter;
  labelKey:
    | "progress.filter.all"
    | "progress.filter.math"
    | "progress.filter.russian"
    | "progress.filter.literature";
}> = [
  { id: "all", labelKey: "progress.filter.all" },
  { id: "math", labelKey: "progress.filter.math" },
  { id: "russian", labelKey: "progress.filter.russian" },
  { id: "literature", labelKey: "progress.filter.literature" },
];

function ProgressItemRow({ item }: { item: ProgressItem }) {
  const t = useT();
  const mastered = isMastered(item.mastery);
  return (
    <li className="progress-item">
      <div className="progress-item__head">
        <h2 className="progress-item__title">
          <Link to={`/lesson/${encodeURIComponent(item.lessonSlug)}`}>
            <MathText text={item.lessonTitle} />
          </Link>
        </h2>
        <StatusBadge
          variant={mastered ? "success" : "info"}
          label={mastered ? t("progress.status.masteredHint") : undefined}
        >
          {mastered ? t("progress.status.mastered") : t("progress.status.inProgress")}
        </StatusBadge>
      </div>
      <ProgressBar
        value={item.mastery * 100}
        label={t("progress.item.masteryLabel", {
          title: plainMathText(item.lessonTitle),
        })}
        valueText={t("progress.item.mastery", {
          percent: Math.round(item.mastery * 100),
        })}
      />
      <dl className="progress-item__meta">
        <div>
          <dt>{t("progress.item.masteryShort")}</dt>
          <dd>{Math.round(item.mastery * 100)} %</dd>
        </div>
        <div>
          <dt>{t("progress.item.attempts")}</dt>
          <dd>{item.attemptsCount}</dd>
        </div>
        <div>
          <dt>{t("progress.item.lastActivity")}</dt>
          <dd>{formatDate(item.lastActivityAt)}</dd>
        </div>
      </dl>
    </li>
  );
}

/** Экран «Прогресс» ученика: сводка, фильтры и список уроков. */
export function ProgressPage() {
  const t = useT();
  const [state, setState] = useState<PageState>({ status: "loading" });
  const [filter, setFilter] = useState<ProgressFilter>("all");

  const load = useCallback(async () => {
    setState({ status: "loading" });
    try {
      const progress = await api.getMyProgress();
      setState({ status: "ready", progress });
    } catch (error) {
      setState({
        status: "error",
        message: isApiError(error)
          ? errorText(error, t, "progress.error")
          : t("progress.error"),
      });
    }
  }, [t]);

  useEffect(() => {
    void load();
  }, [load]);

  const items = state.status === "ready" ? sortByRecentActivity(state.progress.items) : [];
  const visible = useMemo(() => filterProgress(items, filter), [items, filter]);
  const summary = summarizeProgress(items);

  return (
    <section className="progress-page">
      <header className="page-header">
        <h1>{t("progress.title")}</h1>
        <p className="page-subtitle">{t("progress.subtitle")}</p>
      </header>

      {state.status === "loading" ? <SpinnerBlock label={t("progress.loading")} /> : null}

      {state.status === "error" ? (
        <div className="stack">
          <div role="alert">{state.message}</div>
          <Button variant="secondary" onClick={() => void load()}>
            {t("common.retry")}
          </Button>
        </div>
      ) : null}

      {state.status === "ready" ? (
        items.length === 0 ? (
          <EmptyState
            title={t("progress.empty.title")}
            description={t("progress.empty.text")}
            action={
              <Link className="ui-button ui-button--primary" to="/dashboard">
                {t("progress.empty.action")}
              </Link>
            }
          />
        ) : (
          <>
            <div className="progress-summary">
              <article className="progress-metric">
                <h2>{t("progress.summary.mastery")}</h2>
                <p className="progress-metric__value">
                  {t("progress.summary.percent", {
                    percent: Math.round(summary.averageMastery * 100),
                  })}
                </p>
                <ProgressBar
                  value={summary.averageMastery * 100}
                  label={t("progress.summary.mastery")}
                  valueText={t("progress.summary.percent", {
                    percent: Math.round(summary.averageMastery * 100),
                  })}
                />
              </article>
              <article className="progress-metric">
                <h2>{t("progress.summary.inProgress")}</h2>
                <p className="progress-metric__value">{summary.inProgress}</p>
              </article>
              <article className="progress-metric">
                <h2 title={t("progress.summary.masteredHint")}>
                  {t("progress.summary.mastered")}
                </h2>
                <p className="progress-metric__value">{summary.mastered}</p>
                <p className="progress-metric__hint">{t("progress.summary.masteredHint")}</p>
              </article>
              <article className="progress-metric">
                <h2>{t("progress.summary.lastActivity")}</h2>
                <p className="progress-metric__value progress-metric__value--small">
                  {summary.lastActivityAt
                    ? formatDate(summary.lastActivityAt)
                    : t("progress.noActivity")}
                </p>
              </article>
            </div>

            <div className="progress-filters" role="group" aria-label={t("progress.filter.label")}>
              {FILTERS.map((option) => (
                <button
                  key={option.id}
                  type="button"
                  className={`progress-chip ${filter === option.id ? "progress-chip--active" : ""}`}
                  aria-pressed={filter === option.id}
                  onClick={() => setFilter(option.id)}
                >
                  {t(option.labelKey)}
                </button>
              ))}
            </div>

            {visible.length === 0 ? (
              <EmptyState title={t("progress.filter.empty")} />
            ) : (
              <ul className="progress-list">
                {visible.map((item) => (
                  <ProgressItemRow key={item.lessonId} item={item} />
                ))}
              </ul>
            )}
          </>
        )
      ) : null}
    </section>
  );
}
