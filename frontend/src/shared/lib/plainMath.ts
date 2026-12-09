/** Убирает TeX-разметку `$...$`/`$$...$$` для aria-label и заголовков вкладки. */
export function plainMathText(text: string): string {
  return text
    .replace(/\$\$([\s\S]+?)\$\$/g, "$1")
    .replace(/\$([^$\n]+?)\$/g, "$1");
}
