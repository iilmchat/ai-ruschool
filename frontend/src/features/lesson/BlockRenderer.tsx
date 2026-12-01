import type { LessonBlock, LessonBlockType } from "../../shared/api";
import { useT, type TranslationKey } from "../../shared/i18n";
import { Markdown } from "./Markdown";

const LABEL_KEYS: Record<LessonBlockType, TranslationKey> = {
  theory: "lesson.theory",
  example: "lesson.example",
  note: "lesson.note",
  media: "lesson.media",
};

interface BlockRendererProps {
  block: LessonBlock;
}

/** Блок урока: Markdown для theory/example/note и заглушка для media. */
export function BlockRenderer({ block }: BlockRendererProps) {
  const t = useT();
  const label = t(LABEL_KEYS[block.type]);

  if (block.type === "media") {
    return (
      <figure className="lesson-block lesson-block--media">
        {block.mediaUrl ? (
          <a className="ui-button ui-button--secondary" href={block.mediaUrl}>
            {t("lesson.mediaLink")}
          </a>
        ) : (
          <div
            className="lesson-media__placeholder"
            role="img"
            aria-label={t("lesson.mediaSoon")}
          >
            <span aria-hidden="true">▶</span>
          </div>
        )}
        <figcaption>
          <span className="lesson-block__label">{label}</span>
          {block.content ? <Markdown text={block.content} /> : <p>{t("lesson.mediaSoon")}</p>}
        </figcaption>
      </figure>
    );
  }

  return (
    <section className={`lesson-block lesson-block--${block.type}`} aria-label={label}>
      <span className="lesson-block__label" aria-hidden="true">
        {label}
      </span>
      <Markdown text={block.content} />
    </section>
  );
}
