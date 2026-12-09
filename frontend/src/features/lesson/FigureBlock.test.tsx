import { render, screen } from "@testing-library/react";
import { describe, expect, it } from "vitest";
import type { FigureSpec } from "../../shared/api";
import { FigureBlock } from "./FigureBlock";

const figures: Record<string, FigureSpec> = {
  function_plot: {
    kind: "function_plot",
    expr: "x^2",
    domain: [-2, 2],
    yDomain: [-1, 4],
    grid: true,
    label: "y = x²",
    alt: "Парабола y = x в квадрате.",
    desc: "График квадратичной функции на отрезке от минус двух до двух.",
  },
  coordinate_points: {
    kind: "coordinate_points",
    points: [
      { x: 1, y: 2, label: "A" },
      { x: -1, y: 3, label: "B" },
    ],
    grid: true,
    alt: "Две точки на координатной плоскости.",
  },
  number_line: {
    kind: "number_line",
    domain: [0, 5],
    marks: ["0", "1", "2", "3", "4", "5"],
    points: [{ x: 3, label: "x" }],
    alt: "Числовая прямая от нуля до пяти.",
  },
  triangle: {
    kind: "triangle",
    vertices: [
      [0, 0],
      [4, 0],
      [0, 3],
    ],
    labels: ["A", "B", "C"],
    marks: ["4", "3", "5"],
    alt: "Треугольник ABC.",
  },
  angle: {
    kind: "angle",
    vertices: [
      [0, 0],
      [2, 0],
      [1.4, 1.4],
    ],
    labels: ["A", "O", "B"],
    marks: ["45°"],
    alt: "Угол AOB.",
  },
  parallel_lines: {
    kind: "parallel_lines",
    vertices: [
      [0, 2],
      [6, 2],
      [0, 5],
      [6, 5],
    ],
    marks: ["a", "b"],
    alt: "Две параллельные прямые a и b.",
  },
  bar_chart: {
    kind: "bar_chart",
    data: [
      { label: "Пн", value: 3 },
      { label: "Вт", value: 5 },
    ],
    alt: "Столбчатая диаграмма.",
  },
  histogram: {
    kind: "histogram",
    data: [
      { label: "1–2", value: 4 },
      { label: "3–4", value: 6 },
      { label: "5–6", value: 2 },
    ],
    alt: "Гистограмма распределения.",
  },
  polygon: {
    kind: "polygon",
    vertices: [
      [0, 0],
      [4, 0],
      [4, 3],
      [0, 3],
    ],
    labels: ["A", "B", "C", "D"],
    closed: true,
    alt: "Четырёхугольник ABCD.",
  },
  circle: {
    kind: "circle",
    center: [0, 0],
    radius: 3,
    points: [
      { x: 3, y: 0, label: "A" },
      { x: 0, y: 3, label: "B" },
    ],
    arc: { startDeg: 0, endDeg: 90 },
    labels: ["O"],
    alt: "Окружность с центром O.",
  },
};

describe("FigureBlock: 8 видов lesson.v1 v1.2", () => {
  for (const [kind, figure] of Object.entries(figures)) {
    it(`рендерит ${kind} в доступный SVG`, () => {
      const { container } = render(<FigureBlock figure={figure} caption="Подпись" />);
      const svg = container.querySelector("svg");
      expect(svg).not.toBeNull();
      expect(svg?.getAttribute("role")).toBe("img");
      expect(svg?.querySelector("title")?.textContent).toBeTruthy();
      expect(svg?.querySelector("desc")?.textContent).toBeTruthy();
      expect(container).toMatchSnapshot();
    });
  }

  it("number_line: рисует дробные отметки 1/4, 1/2, 3/4", () => {
    const { container } = render(
      <FigureBlock
        figure={{
          kind: "number_line",
          domain: [0, 1],
          marks: ["0", "$\\frac{1}{4}$", "$\\frac{1}{2}$", "$\\frac{3}{4}$", "1"],
          alt: "Дроби на числовом луче.",
        }}
      />,
    );
    const labels = [...container.querySelectorAll(".figure-text")].map(
      (node) => node.textContent,
    );
    expect(labels).toEqual(["0", "1/4", "1/2", "3/4", "1"]);
    expect(container.querySelectorAll(".figure-axis").length).toBe(6);
  });

  it("строит график линейной функции из expr", () => {
    const { container } = render(
      <FigureBlock
        figure={{
          kind: "function_plot",
          expr: "2*x+1",
          domain: [-3, 3],
          alt: "Прямая",
        }}
      />,
    );
    expect(container.querySelector(".figure-shape")).not.toBeNull();
    expect(container.querySelector(".figure-grid")).not.toBeNull();
  });

  it("рисует right_angle и equal на треугольнике", () => {
    const { container } = render(
      <FigureBlock
        figure={{
          kind: "triangle",
          vertices: [
            [0, 0],
            [4, 0],
            [0, 3],
          ],
          labels: ["A", "B", "C"],
          marks: ["right_angle:A", "equal:1:AB,AC"],
          alt: "Прямоугольный треугольник",
        }}
      />,
    );
    const rightAngle = container.querySelector(".figure-mark--right-angle");
    expect(rightAngle).not.toBeNull();
    expect(rightAngle?.getAttribute("aria-hidden")).toBe("true");
    expect(rightAngle?.querySelector(".figure-mark-stroke")).not.toBeNull();

    const ticks = container.querySelectorAll(".figure-mark--equal .figure-mark-stroke");
    expect(ticks).toHaveLength(2);
    expect(container.textContent).not.toContain("right_angle:A");
    expect(container.textContent).not.toContain("equal:1");
  });

  it("рисует right_angle у вершины угла", () => {
    const { container } = render(
      <FigureBlock
        figure={{
          kind: "angle",
          vertices: [
            [0, 0],
            [2, 0],
            [2, 2],
          ],
          labels: ["A", "O", "B"],
          marks: ["right_angle"],
          alt: "Прямой угол",
        }}
      />,
    );
    expect(container.querySelector(".figure-mark--right-angle")).not.toBeNull();
  });

  it("рисует parallel-шевроны и сохраняет неизвестные marks текстом", () => {
    const { container } = render(
      <FigureBlock
        figure={{
          kind: "parallel_lines",
          vertices: [
            [0, 2],
            [6, 2],
            [0, 5],
            [6, 5],
          ],
          labels: ["A", "B", "C", "D"],
          marks: ["parallel:AB,CD", "подпись"],
          alt: "Параллельные прямые",
        }}
      />,
    );
    expect(container.querySelector(".figure-mark--parallel")).not.toBeNull();
    expect(container.querySelectorAll(".figure-mark--parallel polyline")).toHaveLength(4);
    expect(container.textContent).toContain("подпись");
  });

  it("невалидный right_angle/equal показывает текст и не падает", () => {
    const { container } = render(
      <FigureBlock
        figure={{
          kind: "triangle",
          vertices: [
            [0, 0],
            [4, 0],
            [0, 3],
          ],
          labels: ["A", "B", "C"],
          marks: ["right_angle:Z", "equal:1:AB,ZZ"],
          alt: "Треугольник",
        }}
      />,
    );
    expect(container.textContent).toContain("right_angle:Z");
    expect(container.textContent).toContain("equal:1:AB,ZZ");
  });

  it("polygon: замкнутый контур, подписи, marks и корректный viewBox", () => {
    const { container } = render(
      <FigureBlock
        figure={{
          kind: "polygon",
          vertices: [
            [0, 0],
            [4, 0],
            [4, 3],
            [0, 3],
          ],
          labels: ["A", "B", "C", "D"],
          marks: ["right_angle:A", "equal:1:AB,CD"],
          alt: "Четырёхугольник ABCD",
        }}
      />,
    );
    const svg = container.querySelector("svg");
    expect(svg?.getAttribute("viewBox")).toBe("0 0 480 300");
    const polygon = container.querySelector("polygon.figure-shape");
    expect(polygon).not.toBeNull();
    const points = (polygon?.getAttribute("points") ?? "")
      .trim()
      .split(/\s+/)
      .map((pair) => pair.split(",").map(Number));
    expect(points.length).toBe(4);
    for (const [x, y] of points) {
      expect(x).toBeGreaterThanOrEqual(0);
      expect(x).toBeLessThanOrEqual(480);
      expect(y).toBeGreaterThanOrEqual(0);
      expect(y).toBeLessThanOrEqual(300);
    }
    expect(container.textContent).toContain("A");
    expect(container.textContent).toContain("D");
    expect(container.querySelector(".figure-mark--right-angle")).not.toBeNull();
    expect(container.querySelectorAll(".figure-mark--equal .figure-mark-stroke")).toHaveLength(2);
  });

  it("polygon closed=false рисует polyline", () => {
    const { container } = render(
      <FigureBlock
        figure={{
          kind: "polygon",
          vertices: [
            [0, 0],
            [4, 0],
            [2, 3],
          ],
          closed: false,
          alt: "Ломаная",
        }}
      />,
    );
    expect(container.querySelector("polyline.figure-shape")).not.toBeNull();
    expect(container.querySelector("polygon.figure-shape")).toBeNull();
  });

  it("circle: окружность, центр, радиус, точки и дуга", () => {
    const { container } = render(
      <FigureBlock
        figure={{
          kind: "circle",
          center: [0, 0],
          radius: 3,
          points: [
            { x: 3, y: 0, label: "A" },
            { x: 0, y: 3, label: "B" },
          ],
          arc: { startDeg: 0, endDeg: 90 },
          labels: ["O"],
          alt: "Окружность с центром O",
        }}
      />,
    );
    expect(container.querySelector("circle.figure-shape")).not.toBeNull();
    expect(container.querySelector("line.figure-radius")).not.toBeNull();
    expect(container.querySelector("path.figure-arc")?.getAttribute("d")).toContain("A ");
    expect(container.textContent).toContain("O");
    expect(container.textContent).toContain("A");
    expect(container.textContent).toContain("B");
  });

  it("пустые/битые polygon и circle дают плашку", () => {
    const { rerender } = render(
      <FigureBlock figure={{ kind: "polygon", vertices: [[0, 0]], alt: "Битая фигура" }} />,
    );
    expect(screen.getByRole("status").textContent).toContain("Не удалось построить график");

    rerender(
      <FigureBlock figure={{ kind: "circle", center: [0, 0], radius: 0, alt: "Битая фигура" }} />,
    );
    expect(screen.getByRole("status")).toBeDefined();
  });

  it("не падает и показывает плашку при плохом expr", () => {
    render(
      <FigureBlock
        figure={{ kind: "function_plot", expr: "alert(1)", domain: [-2, 2] }}
      />,
    );
    expect(screen.getByRole("status").textContent).toContain("Не удалось построить график");
  });

  it("не падает при отсутствии данных", () => {
    render(<FigureBlock figure={{ kind: "bar_chart", data: [] }} />);
    expect(screen.getByRole("status")).toBeDefined();
  });

  it("берёт alt/desc в title/desc", () => {
    const { container } = render(
      <FigureBlock
        figure={{
          kind: "number_line",
          domain: [0, 3],
          alt: "Короткое описание",
          desc: "Подробное описание для скринридера",
        }}
      />,
    );
    expect(container.querySelector("title")?.textContent).toBe("Короткое описание");
    expect(container.querySelector("desc")?.textContent).toBe(
      "Подробное описание для скринридера",
    );
  });
});
