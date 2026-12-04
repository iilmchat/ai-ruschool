import { useEffect, useRef, useState } from "react";
import {
  api,
  isApiError,
  type ReviewAssistResult,
  type Submission,
} from "../../shared/api";
import { useT, type TranslationKey } from "../../shared/i18n";
import { Alert, Button, StatusBadge, type StatusBadgeVariant } from "../../shared/ui";
import { useAuth } from "../auth/AuthProvider";
import { errorText } from "../auth/errors";

interface AiReviewAssistProps {
  submission: Submission;
}

interface FlagMeta {
  label: TranslationKey;
  description: TranslationKey;
  variant: StatusBadgeVariant;
}

const FLAG_META: Record<string, FlagMeta> = {
  low_effort: {
    label: "teacher.ai.flag.low_effort.label",
    description: "teacher.ai.flag.low_effort.description",
    variant: "warning",
  },
  plagiarism_suspected: {
    label: "teacher.ai.flag.plagiarism_suspected.label",
    description: "teacher.ai.flag.plagiarism_suspected.description",
    variant: "danger",
  },
  ai_assistance_suspected: {
    label: "teacher.ai.flag.ai_assistance_suspected.label",
    description: "teacher.ai.flag.ai_assistance_suspected.description",
    variant: "warning",
  },
  profile_mismatch: {
    label: "teacher.ai.flag.profile_mismatch.label",
    description: "teacher.ai.flag.profile_mismatch.description",
    variant: "info",
  },
};

function percent(value: number): number {
  if (!Number.isFinite(value)) {
    return 0;
  }
  return Math.min(100, Math.max(0, Math.round(value * 100)));
}

/**
 * AI-анализ работы (S-21b): разбор и флаги античита — только сигнал.
 * Вердикт и комментарий остаются ручными; ошибки AI не блокируют ревью.
 */
export function AiReviewAssist({ submission }: AiReviewAssistProps) {
  const t = useT();
  const { user } = useAuth();
  const [result, setResult] = useState<ReviewAssistResult | null>(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [attempted, setAttempted] = useState(false);
  const activeId = useRef(submission.id);

  useEffect(() => {
    activeId.current = submission.id;
    setResult(null);
    setError(null);
    setAttempted(false);
    setLoading(false);
  }, [submission.id]);

  if (user?.role !== "teacher" && user?.role !== "admin") {
    return null;
  }

  const request = async (): Promise<void> => {
    if (loading) {
      return;
    }
    const submissionId = submission.id;
    setLoading(true);
    setError(null);
    setAttempted(true);
    try {
      const data = await api.reviewAssist({
        submissionId,
        force: attempted || submission.status !== "uploaded" || undefined,
      });
      if (activeId.current === submissionId) {
        setResult(data);
      }
    } catch (requestError) {
      if (activeId.current !== submissionId) {
        return;
      }
      if (isApiError(requestError)) {
        if (requestError.code === "ai_unavailable") {
          setError(t("teacher.ai.unavailable"));
        } else if (requestError.code === "rate_limited") {
          setError(t("teacher.ai.rateLimited"));
        } else if (requestError.code === "submission_not_ready") {
          setError(t("teacher.ai.notReady"));
        } else {
          setError(errorText(requestError, t, "teacher.ai.error"));
        }
      } else {
        setError(t("teacher.ai.error"));
      }
    } finally {
      if (activeId.current === submissionId) {
        setLoading(false);
      }
    }
  };

  const knownFlags = (result?.flags ?? []).filter((flag) =>
    Object.prototype.hasOwnProperty.call(FLAG_META, flag.code),
  );
  const titleId = `ai-review-title-${submission.id}`;

  return (
    <section className="ai-review" aria-labelledby={titleId}>
      <div className="ai-review__head">
        <div>
          <h4 id={titleId}>{t("teacher.ai.title")}</h4>
          <p className="hint">{t("teacher.ai.subtitle")}</p>
        </div>
        <Button variant="secondary" loading={loading} onClick={() => void request()}>
          {result ? t("teacher.ai.repeat") : t("teacher.ai.action")}
        </Button>
      </div>

      {loading ? (
        <p className="ai-review__loading" role="status">
          {t("teacher.ai.loading")}
        </p>
      ) : null}

      {error ? <Alert variant="error">{error}</Alert> : null}

      <div className="ai-review__result" aria-live="polite">
        {result ? (
          <>
            <p className="ai-review__confidence">
              {t("teacher.ai.confidence", { percent: percent(result.confidence) })}
            </p>
            <p className="ai-review__analysis">{result.analysis}</p>

            {knownFlags.length > 0 ? (
              <div className="ai-review__flags">
                <h5>{t("teacher.ai.flags")}</h5>
                <ul>
                  {knownFlags.map((flag) => {
                    const meta = FLAG_META[flag.code];
                    return (
                      <li key={flag.code} className="ai-review__flag">
                        <div className="ai-review__flag-head">
                          <StatusBadge variant={meta.variant}>
                            {t(meta.label)}
                          </StatusBadge>
                          {typeof flag.confidence === "number" ? (
                            <span className="hint">
                              {t("teacher.ai.flagConfidence", {
                                percent: percent(flag.confidence),
                              })}
                            </span>
                          ) : null}
                        </div>
                        <p className="hint">{t(meta.description)}</p>
                      </li>
                    );
                  })}
                </ul>
              </div>
            ) : null}

            <p className="ai-review__disclaimer">{t("teacher.ai.disclaimer")}</p>
            {result.provider ? (
              <p className="hint">
                {t("teacher.ai.provider", { provider: result.provider })}
              </p>
            ) : null}
          </>
        ) : null}
      </div>
    </section>
  );
}
