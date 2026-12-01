import type {
  LessonBlockType,
  LessonContent,
  LessonDetail,
  LessonExercise,
  LessonResponse,
} from "./lessonTypes";
import type { ClassSummary } from "./schoolTypes";

/** Сырой класс реального API (`ownerTeacherId`, `inviteCode` может быть null). */
export interface ClassOutRaw {
  id: string;
  name: string;
  grade: number;
  schoolYear: string;
  ownerTeacherId: string;
  inviteCode: string | null;
  memberCount: number;
  createdAt: string;
}

const BLOCK_TYPES: readonly LessonBlockType[] = [
  "theory",
  "example",
  "note",
  "media",
  "figure",
];

function isBlockType(value: string): value is LessonBlockType {
  return (BLOCK_TYPES as readonly string[]).includes(value);
}

function normalizeExercise(raw: LessonExercise): LessonExercise {
  return {
    id: raw.id,
    type: raw.type,
    prompt: raw.prompt,
    points: raw.points ?? 1,
    difficulty: raw.difficulty ?? "easy",
    hints: raw.hints ?? [],
    ...(raw.options ? { options: raw.options } : {}),
    ...(raw.items ? { items: raw.items } : {}),
    ...(raw.pairs ? { pairs: raw.pairs } : {}),
  };
}

/** Реальный `ClassOut` → нормализованный класс UI. */
export function toClassSummary(raw: ClassOutRaw): ClassSummary {
  return {
    id: raw.id,
    name: raw.name,
    grade: raw.grade,
    schoolYear: raw.schoolYear,
    teacherId: raw.ownerTeacherId,
    inviteCode: raw.inviteCode,
    memberCount: raw.memberCount,
    createdAt: raw.createdAt,
  };
}

function toLessonDetailFromContent(
  content: LessonContent,
  fallbackId: string,
  fallbackTitle: string,
): LessonDetail {
  return {
    id: content.id ?? fallbackId,
    subject: content.subject ?? "math",
    grade: content.grade ?? 1,
    unit: content.unit ?? "",
    title: content.title ?? fallbackTitle,
    objectives: content.objectives ?? [],
    estimatedMinutes: content.estimatedMinutes ?? 0,
    blocks: (content.blocks ?? []).map((block) => ({
      type: isBlockType(block.type) ? block.type : "note",
      content: block.content,
      mediaUrl: block.mediaUrl ?? null,
      ...(block.figure ? { figure: block.figure } : {}),
    })),
    exercises: (content.exercises ?? []).map(normalizeExercise),
    homework: (content.homework ?? []).map(normalizeExercise),
  };
}

/**
 * Реальный `GET /lessons/{id}` (S-05) → DTO плеера. Контент вложен в
 * `content`, правильные ответы уже вырезаны сервером (`sanitize_content`).
 */
export function toLessonDetail(response: LessonResponse): LessonDetail {
  return toLessonDetailFromContent(response.content, response.slug || response.id, response.title);
}
