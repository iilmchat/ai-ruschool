import { fireEvent, render, screen } from "@testing-library/react";
import { describe, expect, it, vi } from "vitest";
import type { Assignment, ClassSummary, CourseLesson } from "../../shared/api";
import { AssignmentsTab } from "./AssignmentsTab";

const classes: ClassSummary[] = [
  {
    id: "c-1",
    name: "1 «А»",
    grade: 1,
    schoolYear: "2026/2027",
    teacherId: "t-1",
    inviteCode: "MAT-1A",
    memberCount: 2,
    createdAt: "2026-09-01T00:00:00Z",
  },
];

const lessons: CourseLesson[] = [
  { id: "l-1", slug: "math-g1-u1-l01", title: "Счёт от 1 до 10" },
];

function assignment(
  id: string,
  dueAt: string | null,
  completed: number,
  total: number,
  kind: "classwork" | "homework",
): Assignment {
  return {
    id,
    classId: "c-1",
    lessonId: "l-1",
    lessonSlug: "math-g1-u1-l01",
    lessonTitle: `Урок ${id}`,
    kind,
    dueAt,
    createdAt: "2026-12-01T00:00:00Z",
    completedCount: completed,
    memberCount: total,
    status: "active",
  };
}

const assignments = [
  assignment("later", "2026-12-20T00:00:00Z", 0, 2, "homework"),
  assignment("done", null, 2, 2, "homework"),
  assignment("overdue", "2026-12-01T00:00:00Z", 1, 2, "classwork"),
];

describe("AssignmentsTab", () => {
  it("показывает статусы, фильтр по типу и сортировку по сроку", () => {
    const { container } = render(
      <AssignmentsTab
        assignments={assignments}
        classes={classes}
        lessons={lessons}
        selectedClassId="c-1"
        onCreated={vi.fn()}
      />,
    );

    expect(screen.getByText("Завершено")).toBeDefined();
    expect(screen.getByText("Просрочено")).toBeDefined();
    expect(screen.getByText("Активное")).toBeDefined();

    fireEvent.change(screen.getByLabelText("Тип работы"), {
      target: { value: "classwork" },
    });
    let rows = Array.from(container.querySelectorAll("tbody tr"));
    expect(rows).toHaveLength(1);
    expect(rows[0].textContent).toContain("Урок overdue");

    fireEvent.change(screen.getByLabelText("Тип работы"), {
      target: { value: "all" },
    });
    fireEvent.change(screen.getByLabelText("Сортировка по сроку"), {
      target: { value: "desc" },
    });
    rows = Array.from(container.querySelectorAll("tbody tr"));
    expect(rows[0].textContent).toContain("Урок later");
    expect(rows[1].textContent).toContain("Урок overdue");
    expect(rows[2].textContent).toContain("Урок done");
  });

  it("раскрывает панель создания и пустое состояние", () => {
    render(
      <AssignmentsTab
        assignments={[]}
        classes={classes}
        lessons={lessons}
        selectedClassId="c-1"
        onCreated={vi.fn()}
      />,
    );
    expect(screen.getByText("Назначений пока нет.")).toBeDefined();
    fireEvent.click(screen.getByText("Создать назначение"));
    expect(screen.getByLabelText("Урок")).toBeDefined();
    expect(screen.getByRole("button", { name: "Назначить урок" })).toBeDefined();
  });
});
