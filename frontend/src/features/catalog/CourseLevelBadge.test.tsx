import { render, screen } from "@testing-library/react";
import { describe, expect, it } from "vitest";
import { CourseLevelBadge } from "./CourseLevelBadge";

describe("CourseLevelBadge", () => {
  it("показывает «углублённый» для advanced", () => {
    render(<CourseLevelBadge level="advanced" />);
    const badge = screen.getByText("углублённый");
    expect(badge.className).toContain("ui-status--info");
  });

  it("показывает «базовый» для base", () => {
    render(<CourseLevelBadge level="base" />);
    const badge = screen.getByText("базовый");
    expect(badge.className).toContain("ui-status--neutral");
  });
});
