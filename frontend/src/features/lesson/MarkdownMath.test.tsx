import { render, screen } from "@testing-library/react";
import { describe, expect, it, vi } from "vitest";
import { MarkdownMath } from "./MarkdownMath";

describe("MarkdownMath (KaTeX)", () => {
  it("рендерит inline-формулу в HTML и MathML", () => {
    const { container } = render(<MarkdownMath text="Сколько будет $3 + 4$?" inline />);
    expect(container.querySelector(".katex")).not.toBeNull();
    expect(container.querySelector("math")).not.toBeNull();
    expect(screen.getByText(/Сколько будет/)).toBeDefined();
  });

  it("рендерит display-формулу $$...$$", () => {
    const { container } = render(<MarkdownMath text={"$$x^2 + 1$$"} />);
    expect(container.querySelector(".katex-display")).not.toBeNull();
    expect(container.querySelector("math")).not.toBeNull();
  });

  it("не вырезает SVG-радикал у \\sqrt (иначе корень выглядит как x)", () => {
    const { container } = render(<MarkdownMath text={"$\\sqrt{x}$"} inline />);
    expect(container.querySelector(".katex svg")).not.toBeNull();
    expect(container.querySelector(".katex svg path")).not.toBeNull();
  });

  it("санитизирует HTML из markdown", () => {
    const { container } = render(
      <MarkdownMath text={"Безопасно <script>alert(1)</script> и <b>без тегов</b>"} />,
    );
    expect(container.querySelector("script")).toBeNull();
    expect(container.querySelector("b")).toBeNull();
    expect(screen.getByText(/Безопасно/).textContent).toContain("без тегов");
  });

  it("некорректный TeX показывает исходный текст и не роняет урок", () => {
    const warn = vi.spyOn(console, "warn").mockImplementation(() => undefined);
    const source = "Формула $\\frac{1}{$";
    const { container } = render(<MarkdownMath text={source} inline />);

    expect(container.querySelector(".math-fallback")?.textContent).toBe(source);
    expect(warn).toHaveBeenCalled();
    warn.mockRestore();
  });
});
