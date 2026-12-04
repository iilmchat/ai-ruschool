/** DTO S-21a: AI-анализ работы и флаги античита (только сигнал). */

export type ReviewAssistFlagCode =
  | "low_effort"
  | "plagiarism_suspected"
  | "ai_assistance_suspected"
  | "profile_mismatch";

export interface ReviewAssistFlag {
  /** Белый список S-21a; неизвестные коды UI не показывает. */
  code: string;
  /** 0..1, необязательно. */
  confidence?: number;
}

export interface ReviewAssistResult {
  analysis: string;
  flags: ReviewAssistFlag[];
  /** 0..1 по контракту backend. */
  confidence: number;
  provider?: string;
}

export interface ReviewAssistPayload {
  submissionId: string;
  /** Повторный анализ уже проверенной работы. */
  force?: boolean;
}
