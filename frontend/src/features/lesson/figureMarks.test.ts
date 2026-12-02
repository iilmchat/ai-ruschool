import { describe, expect, it } from "vitest";
import {
  parseFigureMark,
  parseFigureMarks,
  segmentEndpoints,
} from "./figureMarks";

describe("парсер семантических marks", () => {
  it("разбирает right_angle без вершины и с вершиной", () => {
    expect(parseFigureMark("right_angle")).toEqual({ kind: "right_angle", vertex: null });
    expect(parseFigureMark(" right_angle:A ")).toEqual({ kind: "right_angle", vertex: "A" });
    expect(parseFigureMark("right_angle:AB")).toEqual({ kind: "right_angle", vertex: "AB" });
  });

  it("разбирает equal с 1–3 засечками и несколькими отрезками", () => {
    expect(parseFigureMark("equal:1:AB,AC")).toEqual({
      kind: "equal",
      count: 1,
      segments: ["AB", "AC"],
    });
    expect(parseFigureMark("equal:3:AB")).toMatchObject({ kind: "equal", count: 3 });
  });

  it("разбирает parallel с одним или несколькими отрезками", () => {
    expect(parseFigureMark("parallel:AB,CD")).toEqual({
      kind: "parallel",
      segments: ["AB", "CD"],
    });
    expect(parseFigureMark("parallel:AB")).toMatchObject({ kind: "parallel" });
  });

  it("невалидные форматы становятся текстом", () => {
    for (const mark of [
      "equal:0:AB",
      "equal:4:AB",
      "equal:1:",
      "equal:1:A",
      "equal:x:AB",
      "right_angle:",
      "parallel:",
      "parallel:A,B",
      "equal:1:AB,",
    ]) {
      expect(parseFigureMark(mark), mark).toEqual({ kind: "text", text: mark });
    }
  });

  it("неизвестное и пустое — текст без падения", () => {
    expect(parseFigureMark("4")).toEqual({ kind: "text", text: "4" });
    expect(parseFigureMark("right_angle_bad")).toEqual({
      kind: "text",
      text: "right_angle_bad",
    });
    expect(parseFigureMark("")).toEqual({ kind: "text", text: "" });
    expect(parseFigureMarks(undefined)).toEqual([]);
  });

  it("делит отрезок на две подписи вершин", () => {
    expect(segmentEndpoints("AB")).toEqual(["A", "B"]);
    expect(segmentEndpoints("A")).toBeNull();
    expect(segmentEndpoints("ABC")).toBeNull();
  });
});
