import { useId, type ReactNode } from "react";
import type { FigureSpec } from "../../shared/api";
import { useT } from "../../shared/i18n";
import { MarkdownMath } from "./MarkdownMath";
import { parseFigureMarks, segmentEndpoints, type ParsedMark } from "./figureMarks";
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

interface Pixel {
  x: number;
  y: number;
}

function unitVector(from: Pixel, to: Pixel): Pixel | null {
  const dx = to.x - from.x;
  const dy = to.y - from.y;
  const length = Math.hypot(dx, dy);
  return length === 0 ? null : { x: dx / length, y: dy / length };
}

function addScaled(point: Pixel, vector: Pixel, scale: number): Pixel {
  return { x: point.x + vector.x * scale, y: point.y + vector.y * scale };
}

function rightAngleMarker(
  vertex: Pixel,
  first: Pixel,
  second: Pixel,
  key: string,
): ReactNode {
  const u1 = unitVector(vertex, first);
  const u2 = unitVector(vertex, second);
  if (!u1 || !u2) {
    return null;
  }
  const length = Math.min(14, Math.hypot(first.x - vertex.x, first.y - vertex.y) / 3);
  const p1 = addScaled(vertex, u1, length);
  const p2 = { x: p1.x + u2.x * length, y: p1.y + u2.y * length };
  const p3 = addScaled(vertex, u2, length);
  return (
    <g key={key} className="figure-mark figure-mark--right-angle" aria-hidden="true">
      <path
        className="figure-mark-stroke"
        d={`M ${p1.x} ${p1.y} L ${p2.x} ${p2.y} L ${p3.x} ${p3.y}`}
      />
    </g>
  );
}

function tickMarkers(
  start: Pixel,
  end: Pixel,
  count: number,
  key: string,
): ReactNode {
  const direction = unitVector(start, end);
  if (!direction) {
    return null;
  }
  const perpendicular = { x: -direction.y, y: direction.x };
  const length = Math.hypot(end.x - start.x, end.y - start.y);
  const fractions =
    count === 1 ? [0.5] : count === 2 ? [0.42, 0.58] : [0.36, 0.5, 0.64];
  return (
    <g key={key} className="figure-mark figure-mark--equal" aria-hidden="true">
      {fractions.map((fraction, index) => {
        const center = addScaled(start, direction, length * fraction);
        const from = addScaled(center, perpendicular, -6);
        const to = addScaled(center, perpendicular, 6);
        return (
          <line
            key={`${key}-tick-${index}`}
            className="figure-mark-stroke"
            x1={from.x}
            y1={from.y}
            x2={to.x}
            y2={to.y}
          />
        );
      })}
    </g>
  );
}

function chevronMarkers(start: Pixel, end: Pixel, key: string): ReactNode {
  const direction = unitVector(start, end);
  if (!direction) {
    return null;
  }
  const perpendicular = { x: -direction.y, y: direction.x };
  const length = Math.hypot(end.x - start.x, end.y - start.y);
  return (
    <g key={key} className="figure-mark figure-mark--parallel" aria-hidden="true">
      {[0.42, 0.58].map((fraction, index) => {
        const tip = addScaled(start, direction, length * fraction + 4);
        const back = addScaled(tip, direction, -8);
        const left = addScaled(back, perpendicular, 5);
        const right = addScaled(back, perpendicular, -5);
        return (
          <polyline
            key={`${key}-chevron-${index}`}
            className="figure-mark-stroke"
            points={`${left.x},${left.y} ${tip.x},${tip.y} ${right.x},${right.y}`}
          />
        );
      })}
    </g>
  );
}

function unknownMarkTexts(
  marks: ParsedMark[],
  keyPrefix: string,
  x = WIDTH / 2,
  y = PAD - 10,
): ReactNode {
  const texts = marks.filter((mark) => mark.kind === "text");
  if (texts.length === 0) {
    return null;
  }
  return (
    <g className="figure-mark figure-mark--text" aria-hidden="true">
      {texts.map((mark, index) =>
        mark.kind === "text" ? (
          <text
            key={`${keyPrefix}-${index}`}
            className="figure-text"
            x={x}
            y={y + index * 16}
            textAnchor="middle"
          >
            {mark.text}
          </text>
        ) : null,
      )}
    </g>
  );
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

interface NumberLineMark {
  value: number;
  label: string;
}

/**
 * Отметка числового луча: число, `a/b` или `\frac{a}{b}` (в т.ч. в `$...$`).
 * Для дробей подпись остаётся в виде «1/4», а не превращается в 0,25.
 */
function parseNumberLineMark(mark: string): NumberLineMark | null {
  const text = mark.trim().replace(/^\$/, "").replace(/\$$/, "").trim();
  const fraction = text.match(
    /^(-?)(?:(\d+)\s*)?\\frac\s*\{\s*(\d+)\s*\}\s*\{\s*(\d+)\s*\}$/,
  );
  if (fraction) {
    const denominator = Number(fraction[4]);
    if (!Number.isFinite(denominator) || denominator === 0) {
      return null;
    }
    const whole = Number(fraction[2] ?? 0);
    const numerator = Number(fraction[3]);
    const sign = fraction[1] === "-" ? -1 : 1;
    const value = sign * (whole + numerator / denominator);
    const label = whole > 0
      ? `${fraction[1]}${whole} ${numerator}/${denominator}`
      : `${fraction[1]}${numerator}/${denominator}`;
    return { value, label };
  }
  const slash = text.match(/^(-?\d+)\s*\/\s*(\d+)$/);
  if (slash) {
    const denominator = Number(slash[2]);
    if (!Number.isFinite(denominator) || denominator === 0) {
      return null;
    }
    return {
      value: Number(slash[1]) / denominator,
      label: `${Number(slash[1])}/${denominator}`,
    };
  }
  const numeric = Number(text.replace(",", "."));
  return Number.isFinite(numeric)
    ? { value: numeric, label: tickLabel(numeric) }
    : null;
}

function NumberLine({ figure }: { figure: FigureSpec }) {
  const points = pointsOf(figure);
  const marks = (figure.marks ?? [])
    .map(parseNumberLineMark)
    .filter((mark): mark is NumberLineMark => mark !== null);
  const values = [...points.map((point) => point.x), ...marks.map((mark) => mark.value)];
  const domain = finitePair(
    figure.domain,
    values.length > 0 ? [Math.min(...values) - 1, Math.max(...values) + 1] : [0, 10],
  );
  const xScale = linearScale(domain, [PAD, WIDTH - PAD]);
  const y = HEIGHT / 2;
  const ticks =
    marks.length > 0
      ? marks
      : Array.from({ length: 6 }, (_, index) => {
          const value = domain[0] + ((domain[1] - domain[0]) * index) / 5;
          return { value, label: tickLabel(value) };
        });
  return (
    <g>
      <line className="figure-axis" x1={PAD} y1={y} x2={WIDTH - PAD} y2={y} />
      {ticks.map((tick, index) => (
        <g key={`tick-${index}`}>
          <line
            className="figure-axis"
            x1={xScale(tick.value)}
            y1={y - 7}
            x2={xScale(tick.value)}
            y2={y + 7}
          />
          <text
            className="figure-text"
            x={xScale(tick.value)}
            y={y + 24}
            textAnchor="middle"
          >
            {tick.label}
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
  const labels =
    figure.labels && figure.labels.length >= vertices.length
      ? figure.labels
      : vertices.map((_, index) => String.fromCharCode(65 + index));
  const pixel = (index: number): Pixel => ({
    x: xScale(vertices[index][0]),
    y: yScale(vertices[index][1]),
  });
  const labelIndex = (label: string): number => labels.indexOf(label);
  const parsed = parseFigureMarks(figure.marks);
  const markers: ReactNode[] = [];
  const fallback: ParsedMark[] = [];

  for (const mark of parsed) {
    if (mark.kind === "right_angle") {
      const index = withAngle
        ? mark.vertex === null
          ? 1
          : labelIndex(mark.vertex)
        : mark.vertex === null
          ? -1
          : labelIndex(mark.vertex);
      if (index < 0 || (withAngle && index !== 1)) {
        fallback.push({
          kind: "text",
          text: mark.vertex ? `right_angle:${mark.vertex}` : "right_angle",
        });
        continue;
      }
      const first = (index + 1) % vertices.length;
      const second = (index + 2) % vertices.length;
      markers.push(
        rightAngleMarker(pixel(index), pixel(first), pixel(second), `right-angle-${index}`),
      );
      continue;
    }

    if (mark.kind === "equal") {
      let valid = true;
      const segments = mark.segments.map((segment) => {
        const endpoints = segmentEndpoints(segment);
        if (!endpoints) {
          valid = false;
          return null;
        }
        const from = labelIndex(endpoints[0]);
        const to = labelIndex(endpoints[1]);
        if (from < 0 || to < 0 || from === to) {
          valid = false;
          return null;
        }
        return [from, to] as const;
      });
      if (!valid) {
        fallback.push({
          kind: "text",
          text: `equal:${mark.count}:${mark.segments.join(",")}`,
        });
        continue;
      }
      segments.forEach((segment, index) => {
        if (segment) {
          markers.push(
            tickMarkers(
              pixel(segment[0]),
              pixel(segment[1]),
              mark.count,
              `equal-${index}-${segment[0]}-${segment[1]}`,
            ),
          );
        }
      });
      continue;
    }

    if (mark.kind === "parallel" && !withAngle) {
      let valid = true;
      const segments = mark.segments.map((segment) => {
        const endpoints = segmentEndpoints(segment);
        if (!endpoints) {
          valid = false;
          return null;
        }
        const from = labelIndex(endpoints[0]);
        const to = labelIndex(endpoints[1]);
        if (from < 0 || to < 0 || from === to) {
          valid = false;
          return null;
        }
        return [from, to] as const;
      });
      if (!valid) {
        fallback.push({ kind: "text", text: `parallel:${mark.segments.join(",")}` });
        continue;
      }
      segments.forEach((segment, index) => {
        if (segment) {
          markers.push(
            chevronMarkers(
              pixel(segment[0]),
              pixel(segment[1]),
              `parallel-${index}-${segment[0]}-${segment[1]}`,
            ),
          );
        }
      });
      continue;
    }

    fallback.push(
      mark.kind === "text"
        ? mark
        : {
            kind: "text",
            text:
              mark.kind === "parallel"
                ? `parallel:${mark.segments.join(",")}`
                : "right_angle",
          },
    );
  }

  const polygon = vertices.map(([x, y]) => `${xScale(x)},${yScale(y)}`).join(" ");

  return (
    <g>
      {figure.grid ? <Grid /> : null}
      {withAngle ? (
        <>
          <line
            className="figure-shape"
            x1={pixel(1).x}
            y1={pixel(1).y}
            x2={pixel(0).x}
            y2={pixel(0).y}
          />
          <line
            className="figure-shape"
            x1={pixel(1).x}
            y1={pixel(1).y}
            x2={pixel(2).x}
            y2={pixel(2).y}
          />
          <path
            className="figure-arc"
            d={`M ${pixel(0).x} ${pixel(0).y} Q ${xScale(
              (vertices[0][0] + vertices[2][0]) / 2,
            )} ${yScale((vertices[0][1] + vertices[2][1]) / 2)} ${pixel(2).x} ${pixel(2).y}`}
          />
        </>
      ) : (
        <polygon className="figure-shape figure-shape--filled" points={polygon} />
      )}
      {markers}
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
      {unknownMarkTexts(fallback, withAngle ? "angle" : "triangle")}
    </g>
  );
}
function ParallelLines({ figure }: { figure: FigureSpec }) {
  const vertices = verticesOf(figure);
  const lines: Array<[[number, number], [number, number]]> =
    vertices.length >= 4
      ? [
          [vertices[0], vertices[1]],
          [vertices[2], vertices[3]],
        ]
      : [
          [
            [0, 3],
            [6, 3],
          ],
          [
            [0, 6],
            [6, 6],
          ],
        ];
  const all = lines.flat();
  const xs = all.map(([x]) => x);
  const ys = all.map(([, y]) => y);
  const domain = finitePair(figure.domain, [Math.min(...xs) - 1, Math.max(...xs) + 1]);
  const yDomain = finitePair(figure.yDomain, [Math.min(...ys) - 1, Math.max(...ys) + 1]);
  const xScale = linearScale(domain, [PAD, WIDTH - PAD]);
  const yScale = linearScale(yDomain, [HEIGHT - PAD, PAD]);
  const toPixel = ([x, y]: [number, number]): Pixel => ({ x: xScale(x), y: yScale(y) });
  const labels =
    figure.labels && figure.labels.length >= 4
      ? figure.labels
      : ["A", "B", "C", "D"];
  const labelPoints = new Map<string, Pixel>([
    [labels[0], toPixel(lines[0][0])],
    [labels[1], toPixel(lines[0][1])],
    [labels[2], toPixel(lines[1][0])],
    [labels[3], toPixel(lines[1][1])],
  ]);
  const parsed = parseFigureMarks(figure.marks);
  const markers: ReactNode[] = [];
  const fallback: ParsedMark[] = [];

  for (const mark of parsed) {
    if (mark.kind === "parallel" || mark.kind === "equal") {
      let valid = true;
      const segments = mark.segments.map((segment) => {
        const endpoints = segmentEndpoints(segment);
        const from = endpoints ? labelPoints.get(endpoints[0]) : undefined;
        const to = endpoints ? labelPoints.get(endpoints[1]) : undefined;
        if (!from || !to || from === to) {
          valid = false;
          return null;
        }
        return [from, to] as const;
      });
      if (!valid) {
        fallback.push({
          kind: "text",
          text:
            mark.kind === "parallel"
              ? `parallel:${mark.segments.join(",")}`
              : `equal:${mark.count}:${mark.segments.join(",")}`,
        });
        continue;
      }
      segments.forEach((segment, index) => {
        if (!segment) {
          return;
        }
        markers.push(
          mark.kind === "parallel"
            ? chevronMarkers(segment[0], segment[1], `parallel-${index}`)
            : tickMarkers(segment[0], segment[1], mark.count, `equal-${index}`),
        );
      });
      continue;
    }

    fallback.push(
      mark.kind === "text"
        ? mark
        : {
            kind: "text",
            text:
              mark.kind === "right_angle"
                ? mark.vertex
                  ? `right_angle:${mark.vertex}`
                  : "right_angle"
                : "mark",
          },
    );
  }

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
      {markers}
      {unknownMarkTexts(fallback, "parallel")}
    </g>
  );
}
interface Fit {
  minX: number;
  maxX: number;
  minY: number;
  maxY: number;
  scale: number;
  offsetX: number;
  offsetY: number;
}

function fitBounds(minX: number, maxX: number, minY: number, maxY: number): Fit {
  const pad = 1;
  const width = Math.max(0.001, maxX - minX + pad * 2);
  const height = Math.max(0.001, maxY - minY + pad * 2);
  const scale = Math.min((WIDTH - 2 * PAD) / width, (HEIGHT - 2 * PAD) / height);
  const contentWidth = width * scale;
  const contentHeight = height * scale;
  return {
    minX,
    maxX,
    minY,
    maxY,
    scale,
    offsetX: PAD + (WIDTH - 2 * PAD - contentWidth) / 2,
    offsetY: PAD + (HEIGHT - 2 * PAD - contentHeight) / 2,
  };
}

function polygonBounds(figure: FigureSpec): Fit | null {
  const vertices = verticesOf(figure);
  if (vertices.length < 3) {
    return null;
  }
  const xs = vertices.map(([x]) => x);
  const ys = vertices.map(([, y]) => y);
  return fitBounds(Math.min(...xs), Math.max(...xs), Math.min(...ys), Math.max(...ys));
}

function circleGeometry(figure: FigureSpec): {
  cx: number;
  cy: number;
  radius: number;
  fit: Fit;
} | null {
  const center = figure.center;
  if (
    !center ||
    center.length < 2 ||
    !Number.isFinite(center[0]) ||
    !Number.isFinite(center[1]) ||
    !Number.isFinite(figure.radius) ||
    (figure.radius ?? 0) <= 0
  ) {
    return null;
  }
  const [cx, cy] = center;
  const radius = figure.radius as number;
  return {
    cx,
    cy,
    radius,
    fit: fitBounds(cx - radius, cx + radius, cy - radius, cy + radius),
  };
}

function PolygonShape({ figure }: { figure: FigureSpec }) {
  const vertices = verticesOf(figure);
  const fit = polygonBounds(figure);
  if (!fit || vertices.length < 3) {
    return null;
  }
  const xScale = (x: number): number => fit.offsetX + (x - (fit.minX - 1)) * fit.scale;
  const yScale = (y: number): number =>
    fit.offsetY + (fit.maxY + 1 - y) * fit.scale;
  const pixel = (index: number): Pixel => ({
    x: xScale(vertices[index][0]),
    y: yScale(vertices[index][1]),
  });
  const labels =
    figure.labels && figure.labels.length >= vertices.length
      ? figure.labels
      : vertices.map((_, index) => String.fromCharCode(65 + index));
  const labelIndex = (label: string): number => labels.indexOf(label);
  const parsed = parseFigureMarks(figure.marks);
  const markers: ReactNode[] = [];
  const fallback: ParsedMark[] = [];

  for (const mark of parsed) {
    if (mark.kind === "right_angle") {
      const index = mark.vertex === null ? -1 : labelIndex(mark.vertex);
      if (index < 0) {
        fallback.push({
          kind: "text",
          text: mark.vertex ? `right_angle:${mark.vertex}` : "right_angle",
        });
        continue;
      }
      const first = (index + 1) % vertices.length;
      const second = (index + vertices.length - 1) % vertices.length;
      markers.push(
        rightAngleMarker(pixel(index), pixel(first), pixel(second), `polygon-angle-${index}`),
      );
      continue;
    }

    if (mark.kind === "equal" || mark.kind === "parallel") {
      let valid = true;
      const segments = mark.segments.map((segment) => {
        const endpoints = segmentEndpoints(segment);
        const from = endpoints ? labelIndex(endpoints[0]) : -1;
        const to = endpoints ? labelIndex(endpoints[1]) : -1;
        if (from < 0 || to < 0 || from === to) {
          valid = false;
          return null;
        }
        return [from, to] as const;
      });
      if (!valid) {
        fallback.push({
          kind: "text",
          text:
            mark.kind === "parallel"
              ? `parallel:${mark.segments.join(",")}`
              : `equal:${mark.count}:${mark.segments.join(",")}`,
        });
        continue;
      }
      segments.forEach((segment, index) => {
        if (!segment) {
          return;
        }
        markers.push(
          mark.kind === "parallel"
            ? chevronMarkers(
                pixel(segment[0]),
                pixel(segment[1]),
                `polygon-parallel-${index}`,
              )
            : tickMarkers(
                pixel(segment[0]),
                pixel(segment[1]),
                mark.count,
                `polygon-equal-${index}`,
              ),
        );
      });
      continue;
    }

    fallback.push(mark);
  }

  const closed = figure.closed !== false;
  const points = vertices
    .map(([x, y]) => `${xScale(x)},${yScale(y)}`)
    .join(" ");

  return (
    <g>
      {figure.grid ? <Grid /> : null}
      {closed ? (
        <polygon className="figure-shape figure-shape--filled" points={points} />
      ) : (
        <polyline className="figure-shape" points={points} />
      )}
      {markers}
      {vertices.map(([x, y], index) => (
        <g key={`polygon-vertex-${index}`}>
          <circle className="figure-point" cx={xScale(x)} cy={yScale(y)} r={4} />
          <text className="figure-text" x={xScale(x) + 7} y={yScale(y) - 7}>
            {labels[index] ?? String.fromCharCode(65 + index)}
          </text>
        </g>
      ))}
      {unknownMarkTexts(fallback, "polygon")}
    </g>
  );
}

function CircleFigure({ figure }: { figure: FigureSpec }) {
  const geometry = circleGeometry(figure);
  if (!geometry) {
    return null;
  }
  const { cx, cy, radius, fit } = geometry;
  const xScale = (x: number): number => fit.offsetX + (x - (fit.minX - 1)) * fit.scale;
  const yScale = (y: number): number =>
    fit.offsetY + (fit.maxY + 1 - y) * fit.scale;
  const centerX = xScale(cx);
  const centerY = yScale(cy);
  const pixelRadius = radius * fit.scale;
  const points = pointsOf(figure);
  const firstPoint = points[0];
  const radiusTarget = firstPoint
    ? { x: xScale(firstPoint.x), y: yScale(firstPoint.y) }
    : { x: centerX + pixelRadius, y: centerY };

  const startDeg = Number.isFinite(figure.arc?.startDeg) ? (figure.arc?.startDeg as number) : 0;
  const endRaw = Number.isFinite(figure.arc?.endDeg) ? (figure.arc?.endDeg as number) : 0;
  let sweep = endRaw - startDeg;
  while (sweep < 0) {
    sweep += 360;
  }
  sweep = Math.min(sweep, 360);
  const arcPoint = (degrees: number): Pixel => ({
    x: centerX + pixelRadius * Math.cos((degrees * Math.PI) / 180),
    y: centerY - pixelRadius * Math.sin((degrees * Math.PI) / 180),
  });
  const arcPath = (() => {
    // Углы в градусах: 0° — вправо, рост против часовой стрелки.
    // В SVG ось Y направлена вниз, поэтому y = cy - r·sin(α), sweep-flag = 0.
    if (sweep <= 0) {
      return "";
    }
    if (sweep >= 360) {
      const top = arcPoint(startDeg + 180);
      return `M ${centerX + pixelRadius} ${centerY} A ${pixelRadius} ${pixelRadius} 0 1 0 ${top.x} ${top.y} A ${pixelRadius} ${pixelRadius} 0 1 0 ${centerX + pixelRadius} ${centerY}`;
    }
    const start = arcPoint(startDeg);
    const end = arcPoint(startDeg + sweep);
    const largeArc = sweep > 180 ? 1 : 0;
    return `M ${start.x} ${start.y} A ${pixelRadius} ${pixelRadius} 0 ${largeArc} 0 ${end.x} ${end.y}`;
  })();

  return (
    <g>
      {figure.grid ? <Grid /> : null}
      <circle className="figure-shape" cx={centerX} cy={centerY} r={pixelRadius} />
      <line
        className="figure-radius"
        x1={centerX}
        y1={centerY}
        x2={radiusTarget.x}
        y2={radiusTarget.y}
      />
      {arcPath ? <path className="figure-arc" d={arcPath} /> : null}
      <circle className="figure-point" cx={centerX} cy={centerY} r={4} />
      <text className="figure-text" x={centerX - 12} y={centerY + 16}>
        {figure.labels?.[0] ?? "O"}
      </text>
      {points.map((point, index) => (
        <g key={`circle-point-${index}`}>
          <circle className="figure-point" cx={xScale(point.x)} cy={yScale(point.y)} r={5} />
          {point.label ? (
            <text
              className="figure-text"
              x={xScale(point.x) + 7}
              y={yScale(point.y) - 7}
            >
              {point.label}
            </text>
          ) : null}
        </g>
      ))}
      {unknownMarkTexts(
        parseFigureMarks(figure.marks),
        "circle",
        centerX,
        centerY - pixelRadius - 10,
      )}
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
    case "polygon":
      return `Многоугольник с вершинами ${(figure.labels ?? []).join(", ") || "A, B, C"}.`;
    case "circle": {
      const center = figure.center ?? [0, 0];
      return `Окружность с центром (${tickLabel(center[0])}; ${tickLabel(center[1])}) и радиусом ${tickLabel(figure.radius ?? 0)}.`;
    }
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
    case "polygon":
      return polygonBounds(figure) !== null;
    case "circle":
      return circleGeometry(figure) !== null;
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
    case "polygon":
      content = <PolygonShape figure={figure} />;
      break;
    case "circle":
      content = <CircleFigure figure={figure} />;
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
