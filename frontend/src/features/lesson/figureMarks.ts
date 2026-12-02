/**
 * Разбор семантических `marks` lesson.v1 v1.2 (S-16d, KI-022).
 * Неизвестный/невалидный формат возвращается как текст — обратная совместимость.
 */

export interface RightAngleMark {
  kind: "right_angle";
  vertex: string | null;
}

export interface EqualMark {
  kind: "equal";
  count: number;
  segments: string[];
}

export interface ParallelMark {
  kind: "parallel";
  segments: string[];
}

export interface TextMark {
  kind: "text";
  text: string;
}

export type ParsedMark = RightAngleMark | EqualMark | ParallelMark | TextMark;

const SEGMENT_PATTERN = /^[A-Za-zА-Яа-я0-9]{2}$/u;
const VERTEX_PATTERN = /^[A-Za-zА-Яа-я0-9]{1,8}$/u;

function parseSegments(raw: string): string[] | null {
  const parts = raw.split(",").map((segment) => segment.trim());
  if (parts.length === 0 || parts.length > 6 || parts.some((segment) => segment.length === 0)) {
    return null;
  }
  return parts.every((segment) => SEGMENT_PATTERN.test(segment)) ? parts : null;
}

export function parseFigureMark(mark: string): ParsedMark {
  const source = mark.trim();
  if (source.length === 0) {
    return { kind: "text", text: mark };
  }

  if (source === "right_angle") {
    return { kind: "right_angle", vertex: null };
  }

  const rightAngle = /^right_angle:(.+)$/u.exec(source);
  if (rightAngle) {
    const vertex = rightAngle[1].trim();
    return VERTEX_PATTERN.test(vertex)
      ? { kind: "right_angle", vertex }
      : { kind: "text", text: mark };
  }

  const equal = /^equal:(\d+):(.+)$/u.exec(source);
  if (equal) {
    const count = Number(equal[1]);
    const segments = parseSegments(equal[2]);
    if (Number.isInteger(count) && count >= 1 && count <= 3 && segments) {
      return { kind: "equal", count, segments };
    }
    return { kind: "text", text: mark };
  }

  const parallel = /^parallel:(.+)$/u.exec(source);
  if (parallel) {
    const segments = parseSegments(parallel[1]);
    if (segments) {
      return { kind: "parallel", segments };
    }
    return { kind: "text", text: mark };
  }

  return { kind: "text", text: mark };
}

export function parseFigureMarks(marks: string[] | undefined): ParsedMark[] {
  return (marks ?? []).map(parseFigureMark);
}

/** "AB" → ["A","B"]; иначе null (проверка существования — на рендере). */
export function segmentEndpoints(segment: string): [string, string] | null {
  return SEGMENT_PATTERN.test(segment)
    ? [segment[0], segment[1]]
    : null;
}
