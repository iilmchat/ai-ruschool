import {
  useEffect,
  useId,
  useRef,
  useState,
  type KeyboardEvent,
} from "react";
import { plainMathText } from "../lib/plainMath";
import { cx } from "../lib/cx";
import { MathText } from "./MathText";

export interface MathSelectOption {
  value: string;
  label: string;
}

export interface MathSelectProps {
  id?: string;
  value: string;
  options: MathSelectOption[];
  placeholder: string;
  onChange(value: string): void;
  disabled?: boolean;
  className?: string;
  /** Текст для скринридера, если подпись отрисована отдельно. */
  ariaLabel?: string;
}

/**
 * Список выбора с KaTeX-разметкой вариантов (нативный `<option>` не умеет HTML).
 * Сохраняет поведение select: placeholder, стрелки, Home/End, Enter/Escape.
 */
export function MathSelect({
  id,
  value,
  options,
  placeholder,
  onChange,
  disabled,
  className,
  ariaLabel,
}: MathSelectProps) {
  const listId = useId();
  const rootRef = useRef<HTMLDivElement>(null);
  const triggerRef = useRef<HTMLButtonElement>(null);
  const optionRefs = useRef<Array<HTMLButtonElement | null>>([]);
  const [open, setOpen] = useState(false);

  const items = [{ value: "", label: placeholder }, ...options];
  const selected = items.find((item) => item.value === value);

  useEffect(() => {
    if (!open) {
      return;
    }
    const activeIndex = Math.max(
      0,
      items.findIndex((item) => item.value === value),
    );
    optionRefs.current[activeIndex]?.focus();

    const onPointerDown = (event: PointerEvent): void => {
      if (!rootRef.current?.contains(event.target as Node)) {
        setOpen(false);
      }
    };
    document.addEventListener("pointerdown", onPointerDown);
    return () => document.removeEventListener("pointerdown", onPointerDown);
    // items пересобирается каждый рендер; открытие/значение — достаточный триггер.
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [open, value]);

  const close = (focusTrigger = true): void => {
    setOpen(false);
    if (focusTrigger) {
      triggerRef.current?.focus();
    }
  };

  const choose = (next: string): void => {
    onChange(next);
    close();
  };

  const onOptionKeyDown = (
    event: KeyboardEvent<HTMLButtonElement>,
    index: number,
  ): void => {
    if (event.key === "ArrowDown" || event.key === "ArrowUp") {
      event.preventDefault();
      const delta = event.key === "ArrowDown" ? 1 : -1;
      const next = Math.min(Math.max(index + delta, 0), items.length - 1);
      optionRefs.current[next]?.focus();
    } else if (event.key === "Home" || event.key === "End") {
      event.preventDefault();
      optionRefs.current[event.key === "Home" ? 0 : items.length - 1]?.focus();
    } else if (event.key === "Enter" || event.key === " ") {
      event.preventDefault();
      choose(items[index].value);
    } else if (event.key === "Escape") {
      event.preventDefault();
      close();
    } else if (event.key === "Tab") {
      setOpen(false);
    }
  };

  return (
    <div ref={rootRef} className={cx("math-select", className)}>
      <button
        ref={triggerRef}
        id={id}
        type="button"
        className="ui-input math-select__trigger"
        role="combobox"
        aria-haspopup="listbox"
        aria-expanded={open}
        aria-controls={listId}
        aria-label={ariaLabel}
        disabled={disabled}
        onClick={() => setOpen((current) => !current)}
        onKeyDown={(event) => {
          if (disabled) {
            return;
          }
          if (
            event.key === "ArrowDown" ||
            event.key === "ArrowUp" ||
            event.key === "Enter" ||
            event.key === " "
          ) {
            event.preventDefault();
            setOpen(true);
          } else if (event.key === "Escape") {
            setOpen(false);
          }
        }}
      >
        <span className="math-select__value">
          {selected && selected.value !== "" ? (
            <MathText text={selected.label} />
          ) : (
            <span className="math-select__placeholder">{placeholder}</span>
          )}
        </span>
        <span className="math-select__chevron" aria-hidden="true">
          ▾
        </span>
      </button>

      {open ? (
        <ul
          id={listId}
          className="math-select__list"
          role="listbox"
          aria-label={ariaLabel}
        >
          {items.map((item, index) => (
            <li key={item.value || "__placeholder"} role="presentation">
              <button
                ref={(element) => {
                  optionRefs.current[index] = element;
                }}
                type="button"
                role="option"
                aria-selected={item.value === value}
                aria-label={plainMathText(item.label)}
                className={cx(
                  "math-select__option",
                  item.value === value && "math-select__option--selected",
                )}
                onClick={() => choose(item.value)}
                onKeyDown={(event) => onOptionKeyDown(event, index)}
              >
                {item.value === "" ? (
                  <span className="math-select__placeholder">{item.label}</span>
                ) : (
                  <MathText text={item.label} />
                )}
              </button>
            </li>
          ))}
        </ul>
      ) : null}
    </div>
  );
}
