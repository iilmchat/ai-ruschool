import { render, screen } from "@testing-library/react";
import { describe, expect, it } from "vitest";
import { ProgressBar } from "./ProgressBar";

describe("ProgressBar", () => {
  it("имеет role=progressbar и aria-значения", () => {
    render(
      <ProgressBar
        value={0.75 * 100}
        label="Освоение урока"
        valueText="75 %"
      />,
    );
    const bar = screen.getByRole("progressbar", { name: "Освоение урока" });
    expect(bar.getAttribute("aria-valuemin")).toBe("0");
    expect(bar.getAttribute("aria-valuemax")).toBe("100");
    expect(bar.getAttribute("aria-valuenow")).toBe("75");
    expect(bar.getAttribute("aria-valuetext")).toBe("75 %");
  });

  it("ограничивает значение диапазоном", () => {
    render(<ProgressBar value={150} label="Прогресс" />);
    expect(screen.getByRole("progressbar").getAttribute("aria-valuenow")).toBe("100");
  });
});
