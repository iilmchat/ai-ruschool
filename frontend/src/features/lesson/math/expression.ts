/**
 * Безопасный парсер выражений для function_plot (ADR-012).
 *
 * Tokenizer + shunting-yard → RPN → вычисление. Никакого eval/new Function.
 * Разрешено: + - * / ^ ( ), x, числа, sin cos tan sqrt abs log ln lg exp,
 * pi, e. Тригонометрия — в радианах; лимит длины — 256 символов.
 */

const MAX_EXPRESSION_LENGTH = 256;
const FUNCTIONS = new Set([
  "sin",
  "cos",
  "tan",
  "sqrt",
  "abs",
  "log",
  "ln",
  "lg",
  "exp",
]);

type Token =
  | { kind: "number"; value: number }
  | { kind: "variable" }
  | { kind: "constant"; name: "pi" | "e" }
  | { kind: "function"; name: string }
  | { kind: "operator"; op: string }
  | { kind: "lparen" }
  | { kind: "rparen" };

export type CompiledExpression =
  | { ok: true; evaluate: (x: number) => number }
  | { ok: false; error: string };

interface ShuntingResult {
  rpn: Token[];
}

function tokenize(input: string): Token[] | { error: string } {
  const tokens: Token[] = [];
  let index = 0;
  let previous: "value" | "operator" | "lparen" | null = null;

  while (index < input.length) {
    const char = input[index];

    if (/\s/.test(char)) {
      index += 1;
      continue;
    }

    if (/[0-9.]/.test(char)) {
      let raw = "";
      let dots = 0;
      while (index < input.length && /[0-9.]/.test(input[index])) {
        if (input[index] === ".") {
          dots += 1;
          if (dots > 1) {
            return { error: "Некорректное число" };
          }
        }
        raw += input[index];
        index += 1;
      }
      if (raw === "." || raw.endsWith(".")) {
        return { error: "Некорректное число" };
      }
      const value = Number(raw);
      if (!Number.isFinite(value)) {
        return { error: "Некорректное число" };
      }
      tokens.push({ kind: "number", value });
      previous = "value";
      continue;
    }

    if (/[a-zA-Z]/.test(char)) {
      let name = "";
      while (index < input.length && /[a-zA-Z]/.test(input[index])) {
        name += input[index];
        index += 1;
      }
      const lower = name.toLowerCase();
      if (lower === "x") {
        tokens.push({ kind: "variable" });
        previous = "value";
      } else if (lower === "pi" || lower === "e") {
        tokens.push({ kind: "constant", name: lower });
        previous = "value";
      } else if (FUNCTIONS.has(lower)) {
        tokens.push({ kind: "function", name: lower });
        previous = "operator";
      } else {
        return { error: `Неизвестное имя: ${name}` };
      }
      continue;
    }

    if (char === "(") {
      tokens.push({ kind: "lparen" });
      previous = "lparen";
      index += 1;
      continue;
    }
    if (char === ")") {
      tokens.push({ kind: "rparen" });
      previous = "value";
      index += 1;
      continue;
    }
    if ("+-*/^".includes(char)) {
      const unary = char !== "^" && (previous === null || previous === "operator" || previous === "lparen");
      const op = unary ? `${previous === null ? "u" : "h"}${char}` : char;
      tokens.push({ kind: "operator", op });
      previous = "operator";
      index += 1;
      continue;
    }

    return { error: `Недопустимый символ: ${char}` };
  }

  return tokens;
}

function precedence(op: string): number {
  switch (op) {
    case "+":
    case "-":
      return 1;
    case "*":
    case "/":
      return 2;
    case "u+":
    case "u-":
      return 3;
    case "h+":
    case "h-":
      return 5;
    case "^":
      return 4;
    default:
      return 0;
  }
}

function isRightAssociative(op: string): boolean {
  return op === "^" || op === "u-" || op === "u+" || op === "h-" || op === "h+";
}

function toRpn(tokens: Token[]): ShuntingResult | { error: string } {
  const output: Token[] = [];
  const stack: Token[] = [];
  let expectOperand = true;

  for (const token of tokens) {
    if (token.kind === "number" || token.kind === "variable" || token.kind === "constant") {
      output.push(token);
      expectOperand = false;
      continue;
    }

    if (token.kind === "function") {
      stack.push(token);
      expectOperand = true;
      continue;
    }

    if (token.kind === "operator") {
      while (stack.length > 0) {
        const top = stack[stack.length - 1];
        if (top.kind === "operator") {
          const higher = precedence(top.op) > precedence(token.op);
          const equalRight = precedence(top.op) === precedence(token.op) &&
            !isRightAssociative(token.op);
          if (higher || equalRight) {
            output.push(stack.pop() as Token);
            continue;
          }
        }
        break;
      }
      stack.push(token);
      expectOperand = true;
      continue;
    }

    if (token.kind === "lparen") {
      stack.push(token);
      expectOperand = true;
      continue;
    }

    if (token.kind === "rparen") {
      if (expectOperand) {
        return { error: "Пустые скобки или пропущенный операнд" };
      }
      let found = false;
      while (stack.length > 0) {
        const top = stack.pop() as Token;
        if (top.kind === "lparen") {
          found = true;
          break;
        }
        output.push(top);
      }
      if (!found) {
        return { error: "Несбалансированные скобки" };
      }
      if (stack.length > 0 && stack[stack.length - 1].kind === "function") {
        output.push(stack.pop() as Token);
      }
      expectOperand = false;
      continue;
    }
  }

  if (expectOperand) {
    return { error: "Выражение заканчивается оператором" };
  }

  while (stack.length > 0) {
    const top = stack.pop() as Token;
    if (top.kind === "lparen" || top.kind === "rparen") {
      return { error: "Несбалансированные скобки" };
    }
    output.push(top);
  }

  return { rpn: output };
}

function applyFunction(name: string, value: number): number {
  switch (name) {
    case "sin":
      return Math.sin(value);
    case "cos":
      return Math.cos(value);
    case "tan":
      return Math.tan(value);
    case "sqrt":
      return value < 0 ? Number.NaN : Math.sqrt(value);
    case "abs":
      return Math.abs(value);
    case "log":
    case "ln":
      return value > 0 ? Math.log(value) : Number.NaN;
    case "lg":
      return value > 0 ? Math.log10(value) : Number.NaN;
    case "exp":
      return Math.exp(value);
    default:
      return Number.NaN;
  }
}

function evaluateRpn(rpn: Token[], x: number): number {
  const stack: number[] = [];
  for (const token of rpn) {
    if (token.kind === "number") {
      stack.push(token.value);
    } else if (token.kind === "variable") {
      stack.push(x);
    } else if (token.kind === "constant") {
      stack.push(token.name === "pi" ? Math.PI : Math.E);
    } else if (token.kind === "operator") {
      if (token.op.startsWith("u") || token.op.startsWith("h")) {
        const value = stack.pop();
        if (value === undefined) {
          return Number.NaN;
        }
        const negative = token.op === "u-" || token.op === "h-";
        stack.push(negative ? -value : value);
        continue;
      }
      const right = stack.pop();
      const left = stack.pop();
      if (left === undefined || right === undefined) {
        return Number.NaN;
      }
      switch (token.op) {
        case "+":
          stack.push(left + right);
          break;
        case "-":
          stack.push(left - right);
          break;
        case "*":
          stack.push(left * right);
          break;
        case "/":
          stack.push(right === 0 ? Number.NaN : left / right);
          break;
        case "^":
          stack.push(left ** right);
          break;
        default:
          return Number.NaN;
      }
    } else if (token.kind === "function") {
      const value = stack.pop();
      if (value === undefined) {
        return Number.NaN;
      }
      stack.push(applyFunction(token.name, value));
    }
  }
  return stack.length === 1 ? stack[0] : Number.NaN;
}

/** Компилирует выражение; возвращает ошибку вместо исключения. */
export function compileExpression(input: string): CompiledExpression {
  const source = input.trim();
  if (source.length === 0) {
    return { ok: false, error: "Пустое выражение" };
  }
  if (source.length > MAX_EXPRESSION_LENGTH) {
    return { ok: false, error: "Выражение слишком длинное" };
  }

  const tokenized = tokenize(source);
  if ("error" in tokenized) {
    return { ok: false, error: tokenized.error };
  }
  if (tokenized.length === 0) {
    return { ok: false, error: "Пустое выражение" };
  }

  const shunting = toRpn(tokenized);
  if ("error" in shunting) {
    return { ok: false, error: shunting.error };
  }

  return {
    ok: true,
    evaluate: (x: number) => evaluateRpn(shunting.rpn, x),
  };
}

export { MAX_EXPRESSION_LENGTH };
