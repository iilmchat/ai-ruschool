import { Fragment, type ReactNode } from "react";

interface MarkdownProps {
  text: string;
}

function renderInline(text: string, keyPrefix: string): ReactNode[] {
  return text
    .split(/(\*\*[^*]+\*\*)/g)
    .filter((part) => part.length > 0)
    .map((part, index) =>
      part.startsWith("**") && part.endsWith("**") ? (
        <strong key={`${keyPrefix}-b-${index}`}>{part.slice(2, -2)}</strong>
      ) : (
        <Fragment key={`${keyPrefix}-t-${index}`}>{part}</Fragment>
      ),
    );
}

/**
 * Минимальный безопасный Markdown для контента урока: абзацы, переводы строк
 * и `**жирный**`. HTML не вставляется, `dangerouslySetInnerHTML` не нужен.
 */
export function Markdown({ text }: MarkdownProps) {
  const paragraphs = text.split(/\n{2,}/).filter((paragraph) => paragraph.trim().length > 0);
  return (
    <>
      {paragraphs.map((paragraph, paragraphIndex) => (
        <p key={`p-${paragraphIndex}`}>
          {paragraph.split("\n").map((line, lineIndex) => (
            <Fragment key={`l-${paragraphIndex}-${lineIndex}`}>
              {lineIndex > 0 ? <br /> : null}
              {renderInline(line, `${paragraphIndex}-${lineIndex}`)}
            </Fragment>
          ))}
        </p>
      ))}
    </>
  );
}
