/** Склеивает CSS-классы, отбрасывая ложные значения. */
export function cx(...values: Array<string | false | null | undefined>): string {
  return values.filter(Boolean).join(" ");
}
