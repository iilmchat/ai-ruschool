import { Component, Fragment, type ReactNode } from "react";
import katex from "katex";
import ReactMarkdown from "react-markdown";
import remarkMath from "remark-math";
import rehypeKatex from "rehype-katex";
import rehypeSanitize, { defaultSchema } from "rehype-sanitize";
import "katex/dist/katex.min.css";

/**
 * Единый рендер текста урока с KaTeX (ADR-012):
 * `$...$` — inline, `$$...$$` — display, output = htmlAndMathml (a11y).
 * HTML из markdown санитизируется rehype-sanitize; MathML-теги KaTeX
 * разрешены явно, поэтому скринридер получает настоящую математику.
 */

const MATHML_TAGS = [
  "math",
  "semantics",
  "annotation",
  "mrow",
  "mi",
  "mo",
  "mn",
  "ms",
  "mtext",
  "mspace",
  "msup",
  "msub",
  "msubsup",
  "mfrac",
  "msqrt",
  "mroot",
  "mover",
  "munder",
  "munderover",
  "mtable",
  "mtr",
  "mtd",
  "mstyle",
  "mpadded",
  "mphantom",
  "menclose",
  "mmultiscripts",
  "mprescripts",
  "none",
  "merror",
];

const MATH_ATTRIBUTES = [
  "mathvariant",
  "stretchy",
  "width",
  "height",
  "depth",
  "linethickness",
  "columnalign",
  "rowalign",
  "columnspacing",
  "rowspacing",
  "displaystyle",
  "scriptlevel",
  "accent",
  "accentunder",
  "fence",
  "separator",
  "largeop",
  "movablelimits",
  "symmetric",
  "minsize",
  "maxsize",
];

/**
 * KaTeX рисует радикалы, большие скобки и растяжимые стрелки SVG-путями.
 * Без этих тегов rehype-sanitize вырезает знак корня, и `\sqrt{x}`
 * визуально превращается в `x` (опасно для заданий с выбором ответа).
 */
const SVG_TAGS = ["svg", "path", "line", "g", "defs", "use", "rect", "circle"];

const schema = {
  ...defaultSchema,
  tagNames: [
    ...(defaultSchema.tagNames ?? []),
    ...MATHML_TAGS,
    ...SVG_TAGS,
  ],
  attributes: {
    ...defaultSchema.attributes,
    // KaTeX HTML-слой: классы и inline-размеры.
    span: [...(defaultSchema.attributes?.span ?? []), "className", "style"],
    math: ["xmlns", "display", "className", "style"],
    annotation: ["encoding"],
    svg: [
      "xmlns",
      "width",
      "height",
      "viewBox",
      "preserveAspectRatio",
      "className",
      "style",
      "aria-hidden",
      "focusable",
    ],
    path: ["d", "style"],
    line: ["x1", "y1", "x2", "y2", "style"],
    "*": [...(defaultSchema.attributes?.["*"] ?? []), ...MATH_ATTRIBUTES],
  },
};

const INLINE_COMPONENTS = {
  // В inline-полях (кнопки, option, подписи) абзац не нужен.
  p: ({ children }: { children?: ReactNode }) => <Fragment>{children}</Fragment>,
};

interface MathBoundaryProps {
  source: string;
  children: ReactNode;
}

interface MathBoundaryState {
  failed: boolean;
}

/** Некорректный TeX не роняет урок: показываем исходный текст и warn. */
class MathBoundary extends Component<MathBoundaryProps, MathBoundaryState> {
  state: MathBoundaryState = { failed: false };

  static getDerivedStateFromError(): MathBoundaryState {
    return { failed: true };
  }

  componentDidCatch(error: unknown): void {
    console.warn("[MarkdownMath] не удалось отрендерить TeX, показываем исходный текст", error);
  }

  render(): ReactNode {
    if (this.state.failed) {
      return <span className="math-fallback">{this.props.source}</span>;
    }
    return this.props.children;
  }
}

interface MarkdownMathProps {
  text: string;
  /** true — без обёртки `<p>` для option/подписей/кнопок. */
  inline?: boolean;
}

/** Проверяет $...$/$$...$$ до рендера; KaTeX-ошибка → исходный текст. */
function hasInvalidMath(text: string): boolean {
  const expressions: Array<{ source: string; display: boolean }> = [];
  const withoutDisplay = text.replace(/\$\$([\s\S]+?)\$\$/g, (_match, source: string) => {
    expressions.push({ source, display: true });
    return " ";
  });
  withoutDisplay.replace(/\$([^$\n]+?)\$/g, (_match, source: string) => {
    expressions.push({ source, display: false });
    return " ";
  });

  for (const expression of expressions) {
    try {
      katex.renderToString(expression.source, {
        displayMode: expression.display,
        throwOnError: true,
        output: "htmlAndMathml",
      });
    } catch {
      return true;
    }
  }
  return false;
}

/** remark-math распознаёт display-формулу только отдельным блоком. */
function normalizeDisplayMath(text: string): string {
  return text.replace(/\$\$([\s\S]+?)\$\$/g, (_match, source: string) => {
    return `\n\n$$\n${source.trim()}\n$$\n\n`;
  });
}

export function MarkdownMath({ text, inline = false }: MarkdownMathProps) {
  if (hasInvalidMath(text)) {
    console.warn("[MarkdownMath] не удалось отрендерить TeX, показываем исходный текст");
    return <span className="math-fallback">{text}</span>;
  }

  return (
    <MathBoundary key={`${inline ? "i" : "b"}:${text}`} source={text}>
      <ReactMarkdown
        remarkPlugins={[remarkMath]}
        rehypePlugins={[
          [rehypeKatex, { output: "htmlAndMathml", throwOnError: true }],
          [rehypeSanitize, schema],
        ]}
        components={inline ? INLINE_COMPONENTS : undefined}
      >
        {normalizeDisplayMath(text)}
      </ReactMarkdown>
    </MathBoundary>
  );
}
