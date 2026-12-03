import { fireEvent, render, screen, waitFor } from "@testing-library/react";
import { afterEach, describe, expect, it, vi } from "vitest";
import { api, type Submission } from "../../shared/api";
import { ReviewTab } from "./ReviewTab";

function submission(id: string, name: string, status: "uploaded" | "reviewed"): Submission {
  return {
    id,
    studentId: `u-${id}`,
    studentName: name,
    attemptId: "a-1",
    exerciseId: "hw-04",
    originalName: `${id}.png`,
    mime: "image/png",
    sizeBytes: 100,
    status,
    verdict: status === "reviewed" ? "accepted" : null,
    teacherComment: status === "reviewed" ? "Аккуратно" : null,
    createdAt: "2026-12-02T00:00:00Z",
    reviewedAt: status === "reviewed" ? "2026-12-02T01:00:00Z" : null,
    reviewedBy: status === "reviewed" ? "u-teacher" : null,
    signedUrl: "mock://file",
    expiresIn: 300,
  };
}

afterEach(() => {
  vi.restoreAllMocks();
});

describe("ReviewTab", () => {
  it("после принятия переходит к следующей работе", async () => {
    const review = vi
      .spyOn(api, "reviewSubmission")
      .mockResolvedValue(submission("s-1", "Маша", "reviewed"));
    const onReviewed = vi.fn().mockResolvedValue(undefined);
    render(
      <ReviewTab
        uploaded={[submission("s-1", "Маша", "uploaded"), submission("s-2", "Петя", "uploaded")]}
        reviewed={[]}
        loading={false}
        error={false}
        onRetry={vi.fn()}
        onReviewed={onReviewed}
      />,
    );

    expect(screen.getByRole("heading", { level: 3, name: "Ученик: Маша" })).toBeDefined();
    fireEvent.click(screen.getByRole("button", { name: "Принять" }));

    await waitFor(() => expect(review).toHaveBeenCalledTimes(1));
    expect(review.mock.calls[0][1]).toEqual({ verdict: "accepted", comment: null });
    await waitFor(() =>
      expect(screen.getByRole("heading", { level: 3, name: "Ученик: Петя" })).toBeDefined(),
    );
    expect(onReviewed).toHaveBeenCalled();
  });

  it("горячие клавиши работают, но не мешают вводу в textarea", async () => {
    const review = vi
      .spyOn(api, "reviewSubmission")
      .mockResolvedValue(submission("s-1", "Маша", "reviewed"));
    const onReviewed = vi.fn().mockResolvedValue(undefined);
    render(
      <ReviewTab
        uploaded={[submission("s-1", "Маша", "uploaded"), submission("s-2", "Петя", "uploaded")]}
        reviewed={[]}
        loading={false}
        error={false}
        onRetry={vi.fn()}
        onReviewed={onReviewed}
      />,
    );

    const textarea = screen.getByLabelText("Комментарий");
    fireEvent.keyDown(textarea, { key: "a" });
    expect(review).not.toHaveBeenCalled();

    fireEvent.keyDown(document.body, { key: "r" });
    await waitFor(() => expect(review).toHaveBeenCalledTimes(1));
    expect(review.mock.calls[0][1]).toMatchObject({ verdict: "rejected" });
  });

  it("фильтр reviewed показывает вердикт и комментарий", () => {
    render(
      <ReviewTab
        uploaded={[]}
        reviewed={[submission("s-3", "Аня", "reviewed")]}
        loading={false}
        error={false}
        onRetry={vi.fn()}
        onReviewed={vi.fn().mockResolvedValue(undefined)}
      />,
    );
    fireEvent.click(screen.getByRole("button", { name: /Проверенные/ }));
    expect(screen.getByText("Принято")).toBeDefined();
    expect(screen.getByText("Аккуратно")).toBeDefined();
    expect(screen.queryByRole("button", { name: "Принять" })).toBeNull();
  });

  it("пустая очередь показывает «всё проверено»", () => {
    render(
      <ReviewTab
        uploaded={[]}
        reviewed={[]}
        loading={false}
        error={false}
        onRetry={vi.fn()}
        onReviewed={vi.fn().mockResolvedValue(undefined)}
      />,
    );
    expect(screen.getByText("Всё проверено — новых работ нет.")).toBeDefined();
  });
});
