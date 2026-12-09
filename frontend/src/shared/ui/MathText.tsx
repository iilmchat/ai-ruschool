import { lazy, Suspense } from "react";
import { plainMathText } from "../lib/plainMath";

/**
 * Inline-текст с формулами для заголовков и карточек.
 * KaTeX грузится лениво и только если в строке реально есть `$...$`,
 * чтобы основной бандл не раздувался на каждой странице.
 */
const MarkdownMath = lazy(async () => {
  const module = await import("../../features/lesson/MarkdownMath");
  return { default: module.MarkdownMath };
});

export function MathText({ text }: { text: string }) {
  if (!text.includes("$")) {
    return <>{text}</>;
  }
  return (
    <Suspense fallback={<span>{plainMathText(text)}</span>}>
      <MarkdownMath text={text} inline />
    </Suspense>
  );
}
