import { fireEvent, render, screen } from "@testing-library/react";
import { describe, expect, it, vi } from "vitest";
import { MarkdownMath } from "./MarkdownMath";
import { HintLadder } from "./HintLadder";
import {
  FractionAnswer,
  ManualUpload,
  MAX_UPLOAD_BYTES,
  Matching,
  MultiChoice,
  NumericAnswer,
  Ordering,
  SingleChoice,
  TextAnswer,
} from "./widgets";

const previewUrl = "blob:preview";
Object.defineProperty(URL, "createObjectURL", {
  configurable: true,
  writable: true,
  value: vi.fn(() => previewUrl),
});
Object.defineProperty(URL, "revokeObjectURL", {
  configurable: true,
  writable: true,
  value: vi.fn(),
});

function makeFile(name: string, type: string, size = 4): File {
  const file = new File(["test"], name, { type });
  if (size !== 4) {
    Object.defineProperty(file, "size", { value: size });
  }
  return file;
}

describe("Markdown урока", () => {
  it("рендерит абзацы, жирный текст и удаляет HTML", () => {
    const { container } = render(
      <MarkdownMath text={"Первый **важный** шаг.\n\nВторой <b>абзац</b>."} />,
    );
    expect(screen.getByText("важный").tagName).toBe("STRONG");
    expect(screen.getByText(/Второй/).textContent).toContain("Второй абзац.");
    expect(container.querySelector("b")).toBeNull();
  });
});

describe("виджеты заданий", () => {
  it("single_choice: выбор одного варианта", () => {
    const onChange = vi.fn();
    render(<SingleChoice options={["5", "6", "7"]} value={null} onChange={onChange} />);
    fireEvent.click(screen.getByRole("radio", { name: "6" }));
    expect(onChange).toHaveBeenCalledWith(1);
  });

  it("multi_choice: отмечает и снимает варианты", () => {
    const onChange = vi.fn();
    render(<MultiChoice options={["2 + 4", "3 + 3", "5 + 2"]} value={[0]} onChange={onChange} />);
    fireEvent.click(screen.getByRole("checkbox", { name: "5 + 2" }));
    expect(onChange).toHaveBeenLastCalledWith([0, 2]);

    fireEvent.click(screen.getByRole("checkbox", { name: "2 + 4" }));
    expect(onChange).toHaveBeenLastCalledWith([]);
  });

  it("numeric_input: принимает запятую", () => {
    const onChange = vi.fn();
    render(<NumericAnswer value="" onChange={onChange} />);
    fireEvent.change(screen.getByLabelText("Твой ответ"), { target: { value: "5,5" } });
    expect(onChange).toHaveBeenCalledWith("5,5");
  });

  it("ordering: переставляет кнопками и блокирует крайние", () => {
    const onChange = vi.fn();
    render(
      <Ordering
        items={["8", "3", "5", "1"]}
        value={["8", "3", "5", "1"]}
        onChange={onChange}
      />,
    );
    expect((screen.getByRole("button", { name: "Поднять «8» выше" }) as HTMLButtonElement).disabled).toBe(true);
    expect((screen.getByRole("button", { name: "Опустить «1» ниже" }) as HTMLButtonElement).disabled).toBe(true);

    fireEvent.click(screen.getByRole("button", { name: "Поднять «5» выше" }));
    expect(onChange).toHaveBeenCalledWith(["8", "5", "3", "1"]);

    fireEvent.click(screen.getByRole("button", { name: "Опустить «3» ниже" }));
    expect(onChange).toHaveBeenLastCalledWith(["8", "5", "3", "1"]);
  });

  it("text/expression: поле ввода и подсказка для формулы", () => {
    const onChange = vi.fn();
    const { rerender } = render(<TextAnswer value="" onChange={onChange} />);
    fireEvent.change(screen.getByLabelText("Твой ответ"), {
      target: { value: "точка пересечения с осью y" },
    });
    expect(onChange).toHaveBeenCalledWith("точка пересечения с осью y");

    rerender(<TextAnswer value="" expression onChange={onChange} />);
    expect(screen.getByText("Например: 2x или 2*x")).toBeDefined();
    fireEvent.change(screen.getByLabelText("Твой ответ"), {
      target: { value: "2x" },
    });
    expect(onChange).toHaveBeenLastCalledWith("2x");
  });

  it("fraction: вводит числитель и знаменатель", () => {
    const onChange = vi.fn();
    render(
      <FractionAnswer
        numerator=""
        denominator=""
        onChange={onChange}
      />,
    );
    fireEvent.change(screen.getByLabelText("Числитель"), {
      target: { value: "3" },
    });
    expect(onChange).toHaveBeenLastCalledWith("3", "");
    fireEvent.change(screen.getByLabelText("Знаменатель"), {
      target: { value: "5" },
    });
    expect(onChange).toHaveBeenLastCalledWith("", "5");
  });

  it("matching: выбирает ответ для каждого примера", () => {
    const onChange = vi.fn();
    render(
      <Matching
        pairs={[
          { left: "2 + 3", right: "5" },
          { left: "4 + 4", right: "8" },
        ]}
        value={{}}
        onChange={onChange}
      />,
    );
    fireEvent.click(screen.getByRole("combobox", { name: "2 + 3" }));
    fireEvent.click(screen.getByRole("option", { name: "5" }));
    expect(onChange).toHaveBeenCalledWith({ "2 + 3": "5" });
  });

  it("manual_review: отклоняет формат и размер, принимает PNG с превью", () => {
    const onChange = vi.fn();
    const { rerender } = render(<ManualUpload file={null} onChange={onChange} />);
    const input = screen.getByLabelText("Прикрепи работу");

    fireEvent.change(input, { target: { files: [makeFile("note.txt", "text/plain")] } });
    expect(screen.getByText("Подойдёт JPEG, PNG, WebP или PDF.")).toBeDefined();
    expect(onChange).toHaveBeenLastCalledWith(null);

    fireEvent.change(input, {
      target: { files: [makeFile("big.png", "image/png", MAX_UPLOAD_BYTES + 1)] },
    });
    expect(screen.getByText("Файл больше 10 МБ. Выбери файл поменьше.")).toBeDefined();

    const good = makeFile("work.png", "image/png");
    fireEvent.change(input, { target: { files: [good] } });
    expect(onChange).toHaveBeenLastCalledWith(good);

    rerender(<ManualUpload file={good} onChange={onChange} />);
    expect(screen.getByText("Выбрано: work.png")).toBeDefined();
    expect(screen.getByAltText("Предпросмотр работы").getAttribute("src")).toBe(previewUrl);
  });
});

describe("лестница подсказок", () => {
  const hints = ["Сначала найди самое маленькое число.", "Потом сравни остальные."];

  it("выдаёт подсказки по одной и показывает счётчик", () => {
    const onUse = vi.fn();
    const { rerender } = render(
      <HintLadder hints={hints} used={0} onUse={onUse} />,
    );
    expect((screen.getByRole("button", { name: "Подсказка 1 из 2" }) as HTMLButtonElement).disabled).toBe(false);
    expect(screen.getByText("Открыто подсказок: 0")).toBeDefined();

    fireEvent.click(screen.getByRole("button", { name: "Подсказка 1 из 2" }));
    expect(onUse).toHaveBeenCalledTimes(1);

    rerender(<HintLadder hints={hints} used={1} onUse={onUse} />);
    expect(screen.getByText("Подсказка 1:")).toBeDefined();
    expect(screen.getByText(/Сначала найди самое маленькое число/)).toBeDefined();
    expect((screen.getByRole("button", { name: "Подсказка 2 из 2" }) as HTMLButtonElement).disabled).toBe(false);

    rerender(<HintLadder hints={hints} used={2} onUse={onUse} />);
    expect(screen.getByText(/Потом сравни остальные/)).toBeDefined();
    expect((screen.getByRole("button", { name: "Подсказки закончились" }) as HTMLButtonElement).disabled).toBe(true);
    expect(screen.getByText("За каждую подсказку балл ниже на 25 %.")).toBeDefined();
  });

  it("не показывает подсказки до нажатия", () => {
    render(<HintLadder hints={hints} used={0} onUse={vi.fn()} />);
    expect(screen.queryByText(/Сначала найди самое маленькое число/)).toBeNull();
  });
});
