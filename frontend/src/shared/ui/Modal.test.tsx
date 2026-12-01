import { fireEvent, render, screen } from "@testing-library/react";
import { useState } from "react";
import { describe, expect, it, vi } from "vitest";
import { Modal } from "./Modal";

function Harness({ initialOpen = true }: { initialOpen?: boolean }) {
  const [open, setOpen] = useState(initialOpen);
  return (
    <>
      <button type="button" onClick={() => setOpen(true)}>
        Открыть окно
      </button>
      <Modal open={open} title="Как устроена школа" onClose={() => setOpen(false)}>
        <p>Учитель создаёт класс.</p>
      </Modal>
    </>
  );
}

describe("Modal", () => {
  it("не рендерится в закрытом состоянии", () => {
    render(<Harness initialOpen={false} />);
    expect(screen.queryByRole("dialog")).toBeNull();
  });

  it("рендерит диалог с доступным именем и содержимым", () => {
    render(<Harness />);
    const dialog = screen.getByRole("dialog", { name: "Как устроена школа" });
    expect(dialog.getAttribute("aria-modal")).toBe("true");
    expect(screen.getByText("Учитель создаёт класс.")).toBeDefined();
  });

  it("переносит фокус внутрь окна при открытии", () => {
    render(<Harness />);
    const close = screen.getByRole("button", { name: "Закрыть окно" });
    expect(document.activeElement).toBe(close);
  });

  it("закрывается по Escape", () => {
    const onClose = vi.fn();
    render(
      <Modal open title="Подсказка" onClose={onClose}>
        <p>Текст</p>
      </Modal>,
    );
    fireEvent.keyDown(document, { key: "Escape" });
    expect(onClose).toHaveBeenCalledTimes(1);
  });

  it("закрывается кнопкой и кликом по фону, но не по содержимому", () => {
    const onClose = vi.fn();
    render(
      <Modal open title="Подсказка" onClose={onClose}>
        <p>Текст</p>
      </Modal>,
    );
    fireEvent.mouseDown(screen.getByText("Текст"));
    expect(onClose).not.toHaveBeenCalled();

    fireEvent.click(screen.getByRole("button", { name: "Закрыть окно" }));
    expect(onClose).toHaveBeenCalledTimes(1);

    const backdrop = document.querySelector(".ui-modal-backdrop");
    expect(backdrop).not.toBeNull();
    fireEvent.mouseDown(backdrop as Element);
    expect(onClose).toHaveBeenCalledTimes(2);
  });

  it("возвращает фокус на триггер после закрытия", () => {
    render(<Harness initialOpen={false} />);
    const trigger = screen.getByRole("button", { name: "Открыть окно" });
    trigger.focus();
    fireEvent.click(trigger);
    expect(screen.getByRole("dialog")).toBeDefined();
    fireEvent.keyDown(document, { key: "Escape" });
    expect(document.activeElement).toBe(trigger);
  });
});
