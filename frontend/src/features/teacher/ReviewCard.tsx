import { useState } from "react";
import { api, type ReviewVerdict, type Submission } from "../../shared/api";
import { formatDate, useT } from "../../shared/i18n";
import { Alert, Button, Card } from "../../shared/ui";

interface ReviewCardProps {
  submission: Submission;
  onReviewed(): void;
}

/** Карточка работы: превью по signed URL и форма accepted/rejected. */
export function ReviewCard({ submission, onReviewed }: ReviewCardProps) {
  const t = useT();
  const [comment, setComment] = useState("");
  const [busy, setBusy] = useState<ReviewVerdict | null>(null);
  const [error, setError] = useState<string | null>(null);

  const review = async (verdict: ReviewVerdict): Promise<void> => {
    setBusy(verdict);
    setError(null);
    try {
      await api.reviewSubmission(submission.id, { verdict, comment: comment.trim() || null });
      onReviewed();
    } catch {
      setError(t("teacher.review.errorReview"));
    } finally {
      setBusy(null);
    }
  };

  const isImage = submission.mime.startsWith("image/");

  return (
    <Card
      title={t("teacher.review.student", { name: submission.studentName })}
      className="review-card"
    >
      <p className="hint">
        {t("teacher.review.file", { name: submission.originalName })}
      </p>
      <p className="hint">
        {t("teacher.review.uploaded", { date: formatDate(submission.createdAt) })}
      </p>

      {isImage ? (
        <a
          className="review-card__preview-link"
          href={submission.signedUrl}
          target="_blank"
          rel="noreferrer"
        >
          <img
            className="review-card__image"
            src={submission.signedUrl}
            alt={t("teacher.review.imageAlt", { name: submission.studentName })}
            referrerPolicy="no-referrer"
          />
        </a>
      ) : (
        <p className="hint">{t("teacher.review.pdfHint")}</p>
      )}

      <a
        className="ui-button ui-button--secondary"
        href={submission.signedUrl}
        target="_blank"
        rel="noreferrer"
      >
        {t("teacher.review.openFile")}
      </a>

      <div className="ui-field reviewer-comment">
        <label className="ui-field__label" htmlFor={`review-comment-${submission.id}`}>
          {t("teacher.review.comment")}
        </label>
        <textarea
          id={`review-comment-${submission.id}`}
          className="ui-input"
          rows={3}
          maxLength={2000}
          placeholder={t("teacher.review.commentPlaceholder")}
          value={comment}
          onChange={(event) => setComment(event.target.value)}
        />
      </div>

      {error ? <Alert variant="error">{error}</Alert> : null}

      <div className="review-card__actions">
        <Button
          onClick={() => void review("accepted")}
          loading={busy === "accepted"}
          disabled={busy !== null}
        >
          {busy === "accepted" ? t("teacher.review.submitting") : t("teacher.review.accept")}
        </Button>
        <Button
          variant="danger"
          onClick={() => void review("rejected")}
          loading={busy === "rejected"}
          disabled={busy !== null}
        >
          {busy === "rejected" ? t("teacher.review.submitting") : t("teacher.review.reject")}
        </Button>
      </div>
    </Card>
  );
}
