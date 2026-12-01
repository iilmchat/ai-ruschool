import { useId, useState, type DragEvent } from "react";
import { useT } from "../../../shared/i18n";
import { Button } from "../../../shared/ui";
import { MarkdownMath } from "../MarkdownMath";

interface OrderingProps {
  items: string[];
  value: string[];
  onChange(value: string[]): void;
  disabled?: boolean;
}

/** Порядок элементов: кнопки «Выше/Ниже» для клавиатуры и drag-and-drop мышью. */
export function Ordering({ items, value, onChange, disabled }: OrderingProps) {
  const t = useT();
  const hintId = useId();
  const [dragging, setDragging] = useState<number | null>(null);

  const move = (index: number, delta: number): void => {
    const target = index + delta;
    if (target < 0 || target >= value.length) {
      return;
    }
    const next = [...value];
    [next[index], next[target]] = [next[target], next[index]];
    onChange(next);
  };

  const dropAt = (event: DragEvent<HTMLLIElement>, target: number): void => {
    event.preventDefault();
    if (disabled || dragging === null || dragging === target) {
      return;
    }
    const next = [...value];
    const [moved] = next.splice(dragging, 1);
    next.splice(target, 0, moved);
    setDragging(null);
    onChange(next);
  };

  return (
    <div className="widget">
      <p className="widget__legend" id={hintId}>
        {t("lesson.answer.order")}
      </p>
      <p className="hint">{t("lesson.answer.orderHint")}</p>
      <ol className="order-list" aria-describedby={hintId}>
        {value.map((item, index) => (
          <li
            key={item}
            className="order-item"
            draggable={!disabled}
            onDragStart={() => setDragging(index)}
            onDragOver={(event) => event.preventDefault()}
            onDrop={(event) => dropAt(event, index)}
          >
            <span className="order-item__grip" aria-hidden="true">
              ⠿
            </span>
            <span className="order-item__value">
              <MarkdownMath text={item} inline />
            </span>
            <span className="order-item__buttons">
              <Button
                variant="secondary"
                aria-label={t("lesson.order.upItem", { item })}
                disabled={disabled || index === 0}
                onClick={() => move(index, -1)}
              >
                <span aria-hidden="true">↑</span> {t("lesson.order.up")}
              </Button>
              <Button
                variant="secondary"
                aria-label={t("lesson.order.downItem", { item })}
                disabled={disabled || index === value.length - 1}
                onClick={() => move(index, 1)}
              >
                <span aria-hidden="true">↓</span> {t("lesson.order.down")}
              </Button>
            </span>
          </li>
        ))}
      </ol>
      {items.length !== value.length ? (
        <p className="ui-field__error" role="alert">
          {t("lesson.answer.required")}
        </p>
      ) : null}
    </div>
  );
}
