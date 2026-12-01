import type { LessonBlock, LessonBlockType } from "../../shared/api";
import { useT, type TranslationKey } from "../../shared/i18n";
import { FigureBlock } from "./FigureBlock";
import { MarkdownMath } from "./MarkdownMath";

const LABEL_KEYS: Record<LessonBlockType, TranslationKey> = {
  theory: "lesson.theory",
  example: "lesson.example",
  note: "lesson.note",
  media: "lesson.media",
  figure: "lesson.figure",
};

interface BlockRendererProps {
  block: LessonBlock;
}

/** Блок урока: Markdown+KaTeX для theory/example/note, медиа и фигуры. */
export function BlockRenderer({ block }: BlockRendererProps) {
  const t = useT();
  const label = t(LABEL_KEYS[block.type]);

  if (block.type === "figure" && block.figure) {
    return (
      <div className="lesson-block lesson-block--figure">
        <FigureBlock figure={block.figure} caption={block.content} />
      </div>
    );
  }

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
          {block.content ? (
            <MarkdownMath text={block.content} />
          ) : (
            <p>{t("lesson.mediaSoon")}</p>
          )}
        </figcaption>
      </figure>
    );
  }

  return (
    <section className={`lesson-block lesson-block--${block.type}`} aria-label={label}>
      <span className="lesson-block__label" aria-hidden="true">
        {label}
      </span>
      <MarkdownMath text={block.content} />
    </section>
  );
}
