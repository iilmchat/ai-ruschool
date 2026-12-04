import { useCallback, useEffect, useMemo, useState } from "react";
import { api, type ReviewVerdict, type Submission } from "../../shared/api";
import { formatDate, useT } from "../../shared/i18n";
import { Alert, Button, SpinnerBlock } from "../../shared/ui";
import { AiReviewAssist } from "./AiReviewAssist";
import type { QueueFilter } from "./teacherUtils";

interface ReviewTabProps {
  uploaded: Submission[];
  reviewed: Submission[];
  loading: boolean;
  error: boolean;
  onRetry(): void;
  onReviewed(): Promise<void>;
}

function isTypingTarget(target: EventTarget | null): boolean {
  if (!(target instanceof HTMLElement)) {
    return false;
  }
  return Boolean(target.closest("input, textarea, select, [contenteditable='true']"));
}

/** Очередь ревью: фильтр статуса, превью, ревью, автопереход и A/R. */
export function ReviewTab({
  uploaded,
  reviewed,
  loading,
  error,
  onRetry,
  onReviewed,
}: ReviewTabProps) {
  const t = useT();
  const [filter, setFilter] = useState<QueueFilter>("uploaded");
  const [selectedId, setSelectedId] = useState<string | null>(null);
  const [comment, setComment] = useState("");
  const [busy, setBusy] = useState<ReviewVerdict | null>(null);
  const [reviewError, setReviewError] = useState<string | null>(null);
  const [notice, setNotice] = useState<string | null>(null);

  const items = useMemo(
    () => (filter === "uploaded" ? uploaded : reviewed),
    [filter, uploaded, reviewed],
  );
  const selected = items.find((item) => item.id === selectedId) ?? null;

  useEffect(() => {
    if (items.length === 0) {
      setSelectedId(null);
      return;
    }
    if (!selectedId || !items.some((item) => item.id === selectedId)) {
      setSelectedId(items[0].id);
    }
  }, [items, selectedId]);

  useEffect(() => {
    setComment("");
    setReviewError(null);
  }, [selectedId, filter]);

  const review = useCallback(
    async (verdict: ReviewVerdict): Promise<void> => {
      if (!selected || selected.status !== "uploaded" || busy !== null) {
        return;
      }
      const index = uploaded.findIndex((item) => item.id === selected.id);
      const remaining = uploaded.filter((item) => item.id !== selected.id);
      const next = remaining[Math.min(index, Math.max(0, remaining.length - 1))] ?? null;

      setBusy(verdict);
      setReviewError(null);
      try {
        await api.reviewSubmission(selected.id, {
          verdict,
          comment: comment.trim() || null,
        });
        await onReviewed();
        setNotice(t("teacher.review.success"));
        setSelectedId(next ? next.id : null);
      } catch {
        setReviewError(t("teacher.review.errorReview"));
      } finally {
        setBusy(null);
      }
    },
    [busy, comment, onReviewed, selected, t, uploaded],
  );

  useEffect(() => {
    const onKeyDown = (event: KeyboardEvent): void => {
      if (
        event.defaultPrevented ||
        event.ctrlKey ||
        event.metaKey ||
        event.altKey ||
        isTypingTarget(event.target)
      ) {
        return;
      }
      const key = event.key.toLowerCase();
      if (key === "a" || key === "r") {
        event.preventDefault();
        void review(key === "a" ? "accepted" : "rejected");
      }
    };
    document.addEventListener("keydown", onKeyDown);
    return () => document.removeEventListener("keydown", onKeyDown);
  }, [review]);

  const isImage = selected?.mime.startsWith("image/") ?? false;
  const isPdf = selected?.mime === "application/pdf";

  return (
    <div className="teacher-review-tab">
      <h2 className="visually-hidden">{t("teacher.tabs.review")}</h2>

      <div className="review-toolbar">
        <div className="review-filters" role="group" aria-label={t("teacher.review.filter.label")}>
          {(["uploaded", "reviewed"] as const).map((status) => (
            <button
              key={status}
              type="button"
              className={`review-filter ${filter === status ? "review-filter--active" : ""}`}
              aria-pressed={filter === status}
              onClick={() => setFilter(status)}
            >
              {status === "uploaded"
                ? t("teacher.review.filter.uploaded")
                : t("teacher.review.filter.reviewed")}
              <span className="review-filter__count">
                {t("teacher.review.count", {
                  count: status === "uploaded" ? uploaded.length : reviewed.length,
                })}
              </span>
            </button>
          ))}
        </div>
        <p className="hint review-hotkeys">{t("teacher.review.hotkeys")}</p>
      </div>

      {notice ? <Alert variant="success">{notice}</Alert> : null}
      {reviewError ? <Alert variant="error">{reviewError}</Alert> : null}

      {loading ? <SpinnerBlock label={t("teacher.review.loading")} /> : null}
      {error ? (
        <div className="stack">
          <Alert variant="error">{t("teacher.review.errorLoad")}</Alert>
          <Button variant="secondary" onClick={onRetry}>
            {t("teacher.review.retry")}
          </Button>
        </div>
      ) : null}

      {!loading && !error ? (
        items.length === 0 ? (
          <p className="empty-state">
            {filter === "uploaded"
              ? t("teacher.review.emptyUploaded")
              : t("teacher.review.emptyReviewed")}
          </p>
        ) : (
          <div className="review-layout">
            <nav className="review-list" aria-label={t("teacher.review.list")}>
              <ul>
                {items.map((submission) => (
                  <li key={submission.id}>
                    <button
                      type="button"
                      className={`review-list__item ${
                        selected?.id === submission.id ? "review-list__item--active" : ""
                      }`}
                      aria-current={selected?.id === submission.id ? "true" : undefined}
                      onClick={() => setSelectedId(submission.id)}
                    >
                      <span className="review-list__name">{submission.studentName}</span>
                      <span className="review-list__file">{submission.originalName}</span>
                      <span className="review-list__date">
                        {formatDate(submission.createdAt)}
                      </span>
                    </button>
                  </li>
                ))}
              </ul>
            </nav>

            <section className="review-panel" aria-labelledby="review-panel-title">
              {selected ? (
                <>
                  <header className="review-panel__head">
                    <h3 id="review-panel-title">
                      {t("teacher.review.student", { name: selected.studentName })}
                    </h3>
                    <p className="hint">
                      {t("teacher.review.file", { name: selected.originalName })}
                    </p>
                    <p className="hint">
                      {t("teacher.review.uploaded", { date: formatDate(selected.createdAt) })}
                    </p>
                  </header>

                  {isImage ? (
                    <a
                      className="review-card__preview-link"
                      href={selected.signedUrl}
                      target="_blank"
                      rel="noreferrer"
                    >
                      <img
                        className="review-card__image"
                        src={selected.signedUrl}
                        alt={t("teacher.review.imageAlt", { name: selected.studentName })}
                        referrerPolicy="no-referrer"
                      />
                    </a>
                  ) : null}

                  {isPdf ? (
                    <iframe
                      className="review-pdf"
                      title={`PDF: ${selected.originalName}`}
                      src={selected.signedUrl}
                      loading="lazy"
                    />
                  ) : null}

                  <a
                    className="ui-button ui-button--secondary"
                    href={selected.signedUrl}
                    target="_blank"
                    rel="noreferrer"
                  >
                    {t("teacher.review.openFile")}
                  </a>

                  <AiReviewAssist submission={selected} />

                  {selected.status === "uploaded" ? (
                    <>
                      <div className="ui-field reviewer-comment">
                        <label
                          className="ui-field__label"
                          htmlFor={`review-comment-${selected.id}`}
                        >
                          {t("teacher.review.comment")}
                        </label>
                        <textarea
                          id={`review-comment-${selected.id}`}
                          className="ui-input"
                          rows={3}
                          maxLength={2000}
                          placeholder={t("teacher.review.commentPlaceholder")}
                          value={comment}
                          onChange={(event) => setComment(event.target.value)}
                        />
                      </div>
                      <div className="review-card__actions">
                        <Button
                          onClick={() => void review("accepted")}
                          loading={busy === "accepted"}
                          disabled={busy !== null}
                        >
                          {busy === "accepted"
                            ? t("teacher.review.submitting")
                            : t("teacher.review.accept")}
                        </Button>
                        <Button
                          variant="danger"
                          onClick={() => void review("rejected")}
                          loading={busy === "rejected"}
                          disabled={busy !== null}
                        >
                          {busy === "rejected"
                            ? t("teacher.review.submitting")
                            : t("teacher.review.reject")}
                        </Button>
                      </div>
                    </>
                  ) : (
                    <div className="review-verdict">
                      <p>
                        <strong>
                          {selected.verdict === "accepted"
                            ? t("teacher.review.verdict.accepted")
                            : t("teacher.review.verdict.rejected")}
                        </strong>
                      </p>
                      <p>
                        {selected.teacherComment ?? t("teacher.review.noComment")}
                      </p>
                    </div>
                  )}
                </>
              ) : (
                <p className="empty-state">{t("teacher.review.select")}</p>
              )}
            </section>
          </div>
        )
      ) : null}
    </div>
  );
}
