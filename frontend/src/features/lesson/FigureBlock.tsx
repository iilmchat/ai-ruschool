import { useId, type ReactNode } from "react";
import type { FigureSpec } from "../../shared/api";
import { useT } from "../../shared/i18n";
import { MarkdownMath } from "./MarkdownMath";
import { compileExpression } from "./math/expression";

const WIDTH = 480;
const HEIGHT = 300;
const PAD = 38;
const MAX_POINTS = 200;

interface FigureBlockProps {
  figure: FigureSpec;
  caption?: string;
}

type Point = { x: number; y: number; label?: string };

function finitePair(values: number[] | undefined, fallback: [number, number]): [number, number] {
  if (!values || values.length < 2) {
    return fallback;
  }
  const [a, b] = values;
  if (!Number.isFinite(a) || !Number.isFinite(b) || a === b) {
    return fallback;
  }
  return a < b ? [a, b] : [b, a];
}

function pointsOf(figure: FigureSpec): Point[] {
  return (figure.points ?? [])
    .filter((point) => Number.isFinite(point.x))
    .map((point) => ({ x: point.x, y: point.y ?? 0, label: point.label }))
    .slice(0, MAX_POINTS);
}

function verticesOf(figure: FigureSpec): Array<[number, number]> {
  return (figure.vertices ?? [])
    .filter(
      (vertex): vertex is [number, number] =>
        Array.isArray(vertex) &&
        vertex.length === 2 &&
        Number.isFinite(vertex[0]) &&
        Number.isFinite(vertex[1]),
    )
    .slice(0, 8);
}

function dataOf(figure: FigureSpec): Array<{ label: string; value: number }> {
  return (figure.data ?? [])
    .filter((item) => Number.isFinite(item.value))
    .slice(0, 20);
}

function tickLabel(value: number): string {
  const rounded = Math.round(value * 100) / 100;
  return String(rounded).replace(".", ",");
}

function linearScale(
  domain: [number, number],
  range: [number, number],
): (value: number) => number {
  const span = domain[1] - domain[0] || 1;
  return (value) => range[0] + ((value - domain[0]) / span) * (range[1] - range[0]);
}

function Grid({
  xTicks = 8,
  yTicks = 6,
  showAxes = true,
}: {
  xTicks?: number;
  yTicks?: number;
  showAxes?: boolean;
}) {
  const xLines = Array.from({ length: xTicks + 1 }, (_, index) =>
    PAD + ((WIDTH - 2 * PAD) / xTicks) * index,
  );
  const yLines = Array.from({ length: yTicks + 1 }, (_, index) =>
    PAD + ((HEIGHT - 2 * PAD) / yTicks) * index,
  );
  return (
    <g>
      {xLines.map((x) => (
        <line key={`x-${x}`} className="figure-grid" x1={x} y1={PAD} x2={x} y2={HEIGHT - PAD} />
      ))}
      {yLines.map((y) => (
        <line key={`y-${y}`} className="figure-grid" x1={PAD} y1={y} x2={WIDTH - PAD} y2={y} />
      ))}
      {showAxes ? (
        <g>
          <line className="figure-axis" x1={PAD} y1={HEIGHT - PAD} x2={WIDTH - PAD} y2={HEIGHT - PAD} />
          <line className="figure-axis" x1={PAD} y1={HEIGHT - PAD} x2={PAD} y2={PAD} />
          <text className="figure-text" x={WIDTH - PAD + 4} y={HEIGHT - PAD + 4}>
            x
          </text>
          <text className="figure-text" x={PAD - 14} y={PAD - 6}>
            y
          </text>
        </g>
      ) : null}
    </g>
  );
}

function FunctionPlot({ figure }: { figure: FigureSpec }) {
  const domain = finitePair(figure.domain, [-5, 5]);
  const compiled = figure.expr ? compileExpression(figure.expr) : null;
  const samples: Point[] = [];
  if (compiled?.ok) {
    for (let index = 0; index < MAX_POINTS; index += 1) {
      const x = domain[0] + ((domain[1] - domain[0]) * index) / (MAX_POINTS - 1);
      const y = compiled.evaluate(x);
      if (Number.isFinite(y)) {
        samples.push({ x, y });
      }
    }
  }

  if (!compiled?.ok || samples.length === 0) {
    return null;
  }

  const ys = samples.map((sample) => sample.y);
  const yDomain = finitePair(figure.yDomain, [Math.min(...ys), Math.max(...ys)]);
  if (yDomain[0] === yDomain[1]) {
    yDomain[0] -= 1;
    yDomain[1] += 1;
  }
  const xScale = linearScale(domain, [PAD, WIDTH - PAD]);
  const yScale = linearScale(yDomain, [HEIGHT - PAD, PAD]);
  const path = samples
    .map((sample, index) => `${index === 0 ? "M" : "L"}${xScale(sample.x)},${yScale(sample.y)}`)
    .join(" ");

  return (
    <g>
      {figure.grid !== false ? <Grid /> : null}
      <path className="figure-shape" d={path} />
      {pointsOf(figure).map((point, index) => (
        <g key={`p-${index}`}>
          <circle className="figure-point" cx={xScale(point.x)} cy={yScale(point.y)} r={4} />
          {point.label ? (
            <text className="figure-text" x={xScale(point.x) + 6} y={yScale(point.y) - 6}>
              {point.label}
            </text>
          ) : null}
        </g>
      ))}
      <text className="figure-text" x={WIDTH / 2} y={HEIGHT - 8} textAnchor="middle">
        {tickLabel(domain[0])} … {tickLabel(domain[1])}
      </text>
    </g>
  );
}

function CoordinatePoints({ figure }: { figure: FigureSpec }) {
  const points = pointsOf(figure);
  if (points.length === 0) {
    return null;
  }
  const xs = points.map((point) => point.x);
  const ys = points.map((point) => point.y);
  const domain = finitePair(figure.domain, [Math.min(0, ...xs) - 1, Math.max(0, ...xs) + 1]);
  const yDomain = finitePair(figure.yDomain, [Math.min(0, ...ys) - 1, Math.max(0, ...ys) + 1]);
  const xScale = linearScale(domain, [PAD, WIDTH - PAD]);
  const yScale = linearScale(yDomain, [HEIGHT - PAD, PAD]);
  return (
    <g>
      {figure.grid !== false ? <Grid /> : null}
      {points.map((point, index) => (
        <g key={`point-${index}`}>
          <circle className="figure-point" cx={xScale(point.x)} cy={yScale(point.y)} r={5} />
          <text className="figure-text" x={xScale(point.x) + 7} y={yScale(point.y) - 7}>
            {point.label ?? `${tickLabel(point.x)}; ${tickLabel(point.y)}`}
          </text>
        </g>
      ))}
    </g>
  );
}

function NumberLine({ figure }: { figure: FigureSpec }) {
  const points = pointsOf(figure);
  const numericMarks = (figure.marks ?? [])
    .map((mark) => Number(mark.replace(",", ".")))
    .filter((value) => Number.isFinite(value));
  const values = [...points.map((point) => point.x), ...numericMarks];
  const domain = finitePair(
    figure.domain,
    values.length > 0 ? [Math.min(...values) - 1, Math.max(...values) + 1] : [0, 10],
  );
  const xScale = linearScale(domain, [PAD, WIDTH - PAD]);
  const y = HEIGHT / 2;
  const ticks =
    numericMarks.length > 0
      ? numericMarks
      : Array.from({ length: 6 }, (_, index) => domain[0] + ((domain[1] - domain[0]) * index) / 5);
  return (
    <g>
      <line className="figure-axis" x1={PAD} y1={y} x2={WIDTH - PAD} y2={y} />
      {ticks.map((tick, index) => (
        <g key={`tick-${index}`}>
          <line className="figure-axis" x1={xScale(tick)} y1={y - 7} x2={xScale(tick)} y2={y + 7} />
          <text className="figure-text" x={xScale(tick)} y={y + 24} textAnchor="middle">
            {tickLabel(tick)}
          </text>
        </g>
      ))}
      {points.map((point, index) => (
        <g key={`point-${index}`}>
          <circle className="figure-point" cx={xScale(point.x)} cy={y} r={5} />
          {point.label ? (
            <text className="figure-text" x={xScale(point.x)} y={y - 14} textAnchor="middle">
              {point.label}
            </text>
          ) : null}
        </g>
      ))}
    </g>
  );
}

function PolygonFigure({ figure, withAngle }: { figure: FigureSpec; withAngle: boolean }) {
  const vertices = verticesOf(figure);
  if (vertices.length < 3) {
    return null;
  }
  const xs = vertices.map((vertex) => vertex[0]);
  const ys = vertices.map((vertex) => vertex[1]);
  const domain = finitePair(figure.domain, [Math.min(...xs) - 1, Math.max(...xs) + 1]);
  const yDomain = finitePair(figure.yDomain, [Math.min(...ys) - 1, Math.max(...ys) + 1]);
  const xScale = linearScale(domain, [PAD, WIDTH - PAD]);
  const yScale = linearScale(yDomain, [HEIGHT - PAD, PAD]);
  const labels = figure.labels ?? [];
  const marks = figure.marks ?? [];
  const polygon = vertices.map(([x, y]) => `${xScale(x)},${yScale(y)}`).join(" ");

  return (
    <g>
      {figure.grid ? <Grid /> : null}
      {withAngle ? (
        <>
          <line
            className="figure-shape"
            x1={xScale(vertices[1][0])}
            y1={yScale(vertices[1][1])}
            x2={xScale(vertices[0][0])}
            y2={yScale(vertices[0][1])}
          />
          <line
            className="figure-shape"
            x1={xScale(vertices[1][0])}
            y1={yScale(vertices[1][1])}
            x2={xScale(vertices[2][0])}
            y2={yScale(vertices[2][1])}
          />
          <path
            className="figure-arc"
            d={`M ${xScale(vertices[0][0])} ${yScale(vertices[0][1])} Q ${xScale(
              (vertices[0][0] + vertices[2][0]) / 2,
            )} ${yScale((vertices[0][1] + vertices[2][1]) / 2)} ${xScale(
              vertices[2][0],
            )} ${yScale(vertices[2][1])}`}
          />
          {marks[0] ? (
            <text
              className="figure-text"
              x={xScale((vertices[0][0] + vertices[2][0]) / 2)}
              y={yScale((vertices[0][1] + vertices[2][1]) / 2) - 8}
              textAnchor="middle"
            >
              {marks[0]}
            </text>
          ) : null}
        </>
      ) : (
        <polygon className="figure-shape figure-shape--filled" points={polygon} />
      )}
      {vertices.map(([x, y], index) => (
        <g key={`vertex-${index}`}>
          <circle className="figure-point" cx={xScale(x)} cy={yScale(y)} r={4} />
          <text
            className="figure-text"
            x={xScale(x) + (index === 1 ? 8 : -12)}
            y={yScale(y) - 8}
          >
            {labels[index] ?? String.fromCharCode(65 + index)}
          </text>
        </g>
      ))}
      {!withAngle && marks.length > 0
        ? marks.slice(0, vertices.length).map((mark, index) => {
            const next = vertices[(index + 1) % vertices.length];
            const current = vertices[index];
            return (
              <text
                key={`mark-${index}`}
                className="figure-text"
                x={xScale((current[0] + next[0]) / 2)}
                y={yScale((current[1] + next[1]) / 2) - 6}
                textAnchor="middle"
              >
                {mark}
              </text>
            );
          })
        : null}
    </g>
  );
}

function ParallelLines({ figure }: { figure: FigureSpec }) {
  const vertices = verticesOf(figure);
  let lines: Array<[[number, number], [number, number]]>;
  if (vertices.length >= 4) {
    lines = [
      [vertices[0], vertices[1]],
      [vertices[2], vertices[3]],
    ];
  } else {
    lines = [
      [
        [0, 3],
        [6, 3],
      ],
      [
        [0, 6],
        [6, 6],
      ],
    ];
  }
  const all = lines.flat();
  const xs = all.map(([x]) => x);
  const ys = all.map(([, y]) => y);
  const domain = finitePair(figure.domain, [Math.min(...xs) - 1, Math.max(...xs) + 1]);
  const yDomain = finitePair(figure.yDomain, [Math.min(...ys) - 1, Math.max(...ys) + 1]);
  const xScale = linearScale(domain, [PAD, WIDTH - PAD]);
  const yScale = linearScale(yDomain, [HEIGHT - PAD, PAD]);
  return (
    <g>
      {figure.grid ? <Grid /> : null}
      {lines.map(([start, end], index) => (
        <line
          key={`line-${index}`}
          className="figure-shape"
          x1={xScale(start[0])}
          y1={yScale(start[1])}
          x2={xScale(end[0])}
          y2={yScale(end[1])}
        />
      ))}
      {(figure.marks ?? []).map((mark, index) => {
        const line = lines[index % lines.length];
        const x = (line[0][0] + line[1][0]) / 2;
        const y = (line[0][1] + line[1][1]) / 2;
        return (
          <text
            key={`mark-${index}`}
            className="figure-text"
            x={xScale(x)}
            y={yScale(y) - 8}
            textAnchor="middle"
          >
            {mark}
          </text>
        );
      })}
    </g>
  );
}

function ChartFigure({ figure, histogram }: { figure: FigureSpec; histogram: boolean }) {
  const data = dataOf(figure);
  if (data.length === 0) {
    return null;
  }
  const values = data.map((item) => item.value);
  const maxValue = Math.max(1, ...values);
  const minValue = Math.min(0, ...values);
  const chartHeight = HEIGHT - 2 * PAD;
  const zeroY = PAD + (maxValue / (maxValue - minValue || 1)) * chartHeight;
  const slot = (WIDTH - 2 * PAD) / data.length;
  const barWidth = histogram ? slot : slot * 0.62;
  return (
    <g>
      <line
        className="figure-axis"
        x1={PAD}
        y1={zeroY}
        x2={WIDTH - PAD}
        y2={zeroY}
      />
      {data.map((item, index) => {
        const height = (item.value / (maxValue - minValue || 1)) * chartHeight;
        const x = PAD + slot * index + (slot - barWidth) / 2;
        const y = item.value >= 0 ? zeroY - height : zeroY;
        const labelX = PAD + slot * index + slot / 2;
        return (
          <g key={`bar-${index}`}>
            <rect
              className="figure-bar"
              x={x}
              y={y}
              width={barWidth}
              height={Math.abs(height)}
              rx={histogram ? 0 : 3}
            />
            <text className="figure-text" x={labelX} y={HEIGHT - PAD + 20} textAnchor="middle">
              {item.label}
            </text>
            <text className="figure-text" x={labelX} y={y - 6} textAnchor="middle">
              {tickLabel(item.value)}
            </text>
          </g>
        );
      })}
    </g>
  );
}

function figureDescription(figure: FigureSpec): string {
  const points = pointsOf(figure);
  const data = dataOf(figure);
  switch (figure.kind) {
    case "function_plot":
      return `График функции y = ${figure.expr ?? "?"} на отрезке [${figure.domain?.join("; ") ?? "-5; 5"}].`;
    case "coordinate_points":
      return `Точки на координатной плоскости: ${points
        .map((point) => `(${tickLabel(point.x)}; ${tickLabel(point.y)})`)
        .join(", ")}.`;
    case "number_line":
      return `Числовая прямая с отметками: ${(figure.marks ?? []).join(", ")}.`;
    case "triangle":
      return "Треугольник с вершинами и подписями.";
    case "angle":
      return `Угол${figure.marks?.[0] ? ` ${figure.marks[0]}` : ""}.`;
    case "parallel_lines":
      return "Две параллельные прямые.";
    case "bar_chart":
      return `Столбчатая диаграмма: ${data
        .map((item) => `${item.label} — ${tickLabel(item.value)}`)
        .join("; ")}.`;
    case "histogram":
      return `Гистограмма: ${data
        .map((item) => `${item.label} — ${tickLabel(item.value)}`)
        .join("; ")}.`;
    default:
      return "Иллюстрация к уроку.";
  }
}

function functionPlotHasData(figure: FigureSpec): boolean {
  if (!figure.expr || !compileExpression(figure.expr).ok) {
    return false;
  }
  const compiled = compileExpression(figure.expr);
  if (!compiled.ok) {
    return false;
  }
  const domain = finitePair(figure.domain, [-5, 5]);
  for (let index = 0; index <= 20; index += 1) {
    const x = domain[0] + ((domain[1] - domain[0]) * index) / 20;
    if (Number.isFinite(compiled.evaluate(x))) {
      return true;
    }
  }
  return false;
}

function figureHasContent(figure: FigureSpec): boolean {
  switch (figure.kind) {
    case "function_plot":
      return functionPlotHasData(figure);
    case "coordinate_points":
      return pointsOf(figure).length > 0;
    case "triangle":
    case "angle":
      return verticesOf(figure).length >= 3;
    case "bar_chart":
    case "histogram":
      return dataOf(figure).length > 0;
    case "number_line":
    case "parallel_lines":
      return true;
    default:
      return false;
  }
}

/**
 * Рендер figure-блока lesson.v1 v1.2 в доступный SVG (ADR-012).
 * `alt` → `<title>`, `desc` → `<desc>`; при ошибке данных — плашка.
 */
export function FigureBlock({ figure, caption }: FigureBlockProps) {
  const t = useT();
  const titleId = useId();
  const descId = useId();
  const title = figure.alt?.trim() || figure.label?.trim() || figureDescription(figure);
  const description = figure.desc?.trim() || figureDescription(figure);

  if (!figureHasContent(figure)) {
    return (
      <p className="figure-fallback" role="status">
        {t("lesson.figure.error")}
      </p>
    );
  }

  let content: ReactNode = null;
  switch (figure.kind) {
    case "function_plot":
      content = functionPlotHasData(figure) ? <FunctionPlot figure={figure} /> : null;
      break;
    case "coordinate_points":
      content = <CoordinatePoints figure={figure} />;
      break;
    case "number_line":
      content = <NumberLine figure={figure} />;
      break;
    case "triangle":
      content = <PolygonFigure figure={figure} withAngle={false} />;
      break;
    case "angle":
      content = <PolygonFigure figure={figure} withAngle />;
      break;
    case "parallel_lines":
      content = <ParallelLines figure={figure} />;
      break;
    case "bar_chart":
      content = <ChartFigure figure={figure} histogram={false} />;
      break;
    case "histogram":
      content = <ChartFigure figure={figure} histogram />;
      break;
    default:
      content = null;
  }

  if (content === null) {
    return (
      <p className="figure-fallback" role="status">
        {t("lesson.figure.error")}
      </p>
    );
  }

  return (
    <div className="figure-block">
      <svg
        className="figure-svg"
        viewBox={`0 0 ${WIDTH} ${HEIGHT}`}
        role="img"
        aria-labelledby={`${titleId} ${descId}`}
      >
        <title id={titleId}>{title}</title>
        <desc id={descId}>{description}</desc>
        {content}
      </svg>
      {caption ? (
        <p className="figure-caption">
          <MarkdownMath text={caption} inline />
        </p>
      ) : null}
    </div>
  );
}
