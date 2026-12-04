import { fireEvent, render, screen, waitFor } from "@testing-library/react";
import { afterEach, describe, expect, it, vi } from "vitest";
import { ApiError, api, type Submission } from "../../shared/api";
import { AiReviewAssist } from "./AiReviewAssist";

const auth = vi.hoisted(() => ({ role: "teacher" as "teacher" | "admin" | "student" }));

vi.mock("../auth/AuthProvider", () => ({
  useAuth: () => ({
    user: { id: "u-teacher", role: auth.role, displayName: "Анна Петровна" },
  }),
}));

const submission: Submission = {
  id: "s-1",
  studentId: "u-masha",
  studentName: "Маша",
  attemptId: "a-1",
  exerciseId: "hw-04",
  originalName: "work.png",
  mime: "image/png",
  sizeBytes: 100,
  status: "uploaded",
  verdict: null,
  teacherComment: null,
  createdAt: "2026-12-04T09:00:00Z",
  reviewedAt: null,
  reviewedBy: null,
  signedUrl: "mock://file",
  expiresIn: 300,
};

const result = {
  analysis: "Ученик показал ход решения.",
  flags: [
    { code: "low_effort", confidence: 0.5 },
    { code: "plagiarism_suspected" },
    { code: "ai_assistance_suspected", confidence: 0.25 },
    { code: "profile_mismatch", confidence: 0.4 },
  ],
  confidence: 0.62,
  provider: "mock-local",
};

afterEach(() => {
  auth.role = "teacher";
  vi.restoreAllMocks();
});

describe("AiReviewAssist", () => {
  it("показывает анализ, уверенность и флаги с расшифровкой", async () => {
    const assist = vi.spyOn(api, "reviewAssist").mockResolvedValue(result);
    render(<AiReviewAssist submission={submission} />);

    fireEvent.click(screen.getByRole("button", { name: "Помочь проверить" }));

    expect(await screen.findByText("Ученик показал ход решения.")).toBeDefined();
    expect(assist).toHaveBeenCalledWith({ submissionId: "s-1", force: undefined });
    expect(screen.getByText("Уверенность AI: 62 %")).toBeDefined();
    expect(screen.getByText("Мало усилий")).toBeDefined();
    expect(screen.getByText("Возможное совпадение")).toBeDefined();
    expect(screen.getByText("Возможно, помогал ИИ")).toBeDefined();
    expect(screen.getByText("Не похоже на профиль")).toBeDefined();
    expect(screen.getByText("уверенность 25 %")).toBeDefined();
    expect(
      screen.getByText("Сигнал, а не вердикт — решение за учителем"),
    ).toBeDefined();
    expect(screen.getByText("Провайдер: mock-local")).toBeDefined();
  });

  it("повторный запрос идёт с force", async () => {
    const assist = vi.spyOn(api, "reviewAssist").mockResolvedValue(result);
    render(<AiReviewAssist submission={submission} />);

    fireEvent.click(screen.getByRole("button", { name: "Помочь проверить" }));
    await screen.findByText("Ученик показал ход решения.");
    fireEvent.click(screen.getByRole("button", { name: "Повторить анализ" }));

    await waitFor(() => expect(assist).toHaveBeenCalledTimes(2));
    expect(assist.mock.calls[1][0]).toEqual({ submissionId: "s-1", force: true });
  });

  it("не показывает неизвестные флаги", async () => {
    vi.spyOn(api, "reviewAssist").mockResolvedValue({
      ...result,
      flags: [{ code: "unknown_flag" }, { code: "low_effort" }],
    });
    render(<AiReviewAssist submission={submission} />);
    fireEvent.click(screen.getByRole("button", { name: "Помочь проверить" }));

    expect(await screen.findByText("Мало усилий")).toBeDefined();
    expect(screen.queryByText("unknown_flag")).toBeNull();
  });

  it("выводит analysis только текстом, без HTML", async () => {
    vi.spyOn(api, "reviewAssist").mockResolvedValue({
      ...result,
      analysis: "<b>жирный</b><script>alert(1)</script>",
    });
    const { container } = render(<AiReviewAssist submission={submission} />);
    fireEvent.click(screen.getByRole("button", { name: "Помочь проверить" }));

    expect(await screen.findByText("<b>жирный</b><script>alert(1)</script>")).toBeDefined();
    expect(container.querySelector(".ai-review__analysis b")).toBeNull();
    expect(container.querySelector(".ai-review__analysis script")).toBeNull();
  });

  it("показывает 503 и 429 понятными сообщениями", async () => {
    const assist = vi.spyOn(api, "reviewAssist");
    assist.mockRejectedValueOnce(
      new ApiError(503, "ai_unavailable", "AI временно недоступен"),
    );
    const { rerender } = render(<AiReviewAssist submission={submission} />);
    fireEvent.click(screen.getByRole("button", { name: "Помочь проверить" }));
    expect(
      await screen.findByText("AI временно недоступен. Продолжайте проверку вручную."),
    ).toBeDefined();

    assist.mockRejectedValueOnce(new ApiError(429, "rate_limited", "slow"));
    rerender(<AiReviewAssist submission={{ ...submission, id: "s-2" }} />);
    fireEvent.click(screen.getByRole("button", { name: "Помочь проверить" }));
    expect(await screen.findByText(/AI перегружен/)).toBeDefined();
  });

  it("не показывает кнопку ученику", () => {
    auth.role = "student";
    render(<AiReviewAssist submission={submission} />);
    expect(screen.queryByRole("button", { name: "Помочь проверить" })).toBeNull();
    expect(screen.queryByText("AI-анализ")).toBeNull();
  });
});
