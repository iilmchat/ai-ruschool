import { useEffect, useId, useState, type ChangeEvent } from "react";
import { useT } from "../../../shared/i18n";
import { cx } from "../../../shared/lib/cx";

/** Лимит и типы из ADR-006 / задачи S-08 (реальная отправка — S-06). */
export const MAX_UPLOAD_BYTES = 10 * 1024 * 1024;
export const UPLOAD_ACCEPT = "image/jpeg,image/png,image/webp,application/pdf";
const ALLOWED_TYPES = new Set([
  "image/jpeg",
  "image/png",
  "image/webp",
  "application/pdf",
]);

interface ManualUploadProps {
  file: File | null;
  onChange(file: File | null): void;
  disabled?: boolean;
}

/**
 * Ручная работа: выбор файла с проверкой типа/размера и локальным превью.
 * Отправка в S3 и очередь ревью выполняется в LessonPlayer (S-06).
 */
export function ManualUpload({ file, onChange, disabled }: ManualUploadProps) {
  const t = useT();
  const inputId = useId();
  const hintId = `${inputId}-hint`;
  const errorId = `${inputId}-error`;
  const [error, setError] = useState<string | null>(null);
  const [previewUrl, setPreviewUrl] = useState<string | null>(null);

  useEffect(() => {
    if (!file || !file.type.startsWith("image/")) {
      setPreviewUrl(null);
      return;
    }
    const url = URL.createObjectURL(file);
    setPreviewUrl(url);
    return () => URL.revokeObjectURL(url);
  }, [file]);

  const select = (event: ChangeEvent<HTMLInputElement>): void => {
    const selected = event.target.files?.[0] ?? null;
    setError(null);
    if (!selected) {
      onChange(null);
      return;
    }
    if (!ALLOWED_TYPES.has(selected.type)) {
      setError(t("lesson.answer.fileFormat"));
      event.target.value = "";
      onChange(null);
      return;
    }
    if (selected.size > MAX_UPLOAD_BYTES) {
      setError(t("lesson.answer.fileSize"));
      event.target.value = "";
      onChange(null);
      return;
    }
    onChange(selected);
  };

  const describedBy = [hintId, error ? errorId : null].filter(Boolean).join(" ");

  return (
    <div className="widget manual-upload">
      <label className="ui-field__label" htmlFor={inputId}>
        {t("lesson.answer.manual")}
      </label>
      <p className="ui-field__hint" id={hintId}>
        {t("lesson.answer.manualHint")}
      </p>
      <input
        id={inputId}
        className={cx("ui-input", "manual-upload__input", error && "ui-input--invalid")}
        type="file"
        accept={UPLOAD_ACCEPT}
        onChange={select}
        disabled={disabled}
        aria-describedby={describedBy}
        aria-invalid={error ? true : undefined}
      />
      {error ? (
        <p className="ui-field__error" id={errorId} role="alert">
          {error}
        </p>
      ) : null}

      {file ? (
        <div className="manual-preview">
          <p className="manual-preview__name">
            {t("lesson.answer.manualChosen", { name: file.name })}
          </p>
          {previewUrl ? (
            <img
              className="manual-preview__image"
              src={previewUrl}
              alt={t("lesson.answer.manualPreview")}
            />
          ) : null}
        </div>
      ) : null}

      <p className="hint">{t("lesson.answer.manualStub")}</p>
    </div>
  );
}
