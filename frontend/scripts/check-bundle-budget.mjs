import { readdirSync, readFileSync, statSync } from "node:fs";
import { gzipSync } from "node:zlib";
import { fileURLToPath } from "node:url";

/**
 * Бюджеты S-11a/S-12b:
 * - main (entry) JS gzip ≤ 130 kB;
 * - lesson route JS (LessonPage + KaTeX/figure chunks) gzip ≤ 160 kB.
 * Запускать после `npm run build`.
 */
const MAIN_BUDGET = Number(process.env.MAIN_BUDGET_BYTES ?? 130 * 1024);
const LESSON_BUDGET = Number(process.env.LESSON_BUDGET_BYTES ?? 160 * 1024);
const assetsDir = fileURLToPath(new URL("../dist/assets/", import.meta.url));

const files = readdirSync(assetsDir).filter((file) => file.endsWith(".js"));
if (files.length === 0) {
  console.error("budget: в dist/assets нет JS — сначала выполните npm run build");
  process.exit(1);
}

const rows = files
  .map((file) => {
    const path = `${assetsDir}${file}`;
    const raw = readFileSync(path);
    return { file, raw: statSync(path).size, gzip: gzipSync(raw).length };
  })
  .sort((a, b) => b.gzip - a.gzip);

for (const row of rows) {
  console.log(
    `${row.file}\t${(row.raw / 1024).toFixed(1)} kB\tgzip ${(row.gzip / 1024).toFixed(1)} kB`,
  );
}

const main = rows.find((row) => /^index-.*\.js$/.test(row.file));
const lessonRows = rows.filter((row) => /^(LessonPage|lesson)-.*\.js$/.test(row.file));
const lessonTotal = lessonRows.reduce((sum, row) => sum + row.gzip, 0);

if (!main) {
  console.error("budget: не найден entry-чанк index-*.js");
  process.exit(1);
}

const kb = (bytes) => (bytes / 1024).toFixed(1);
console.log(`\nmain ${main.file}: ${kb(main.gzip)} kB / ${kb(MAIN_BUDGET)} kB gzip`);
console.log(
  `lesson route (${lessonRows.length} js): ${kb(lessonTotal)} kB / ${kb(LESSON_BUDGET)} kB gzip`,
);

if (main.gzip > MAIN_BUDGET) {
  console.error("budget: превышен лимит main JS gzip");
  process.exit(1);
}
if (lessonRows.length === 0 || lessonTotal > LESSON_BUDGET) {
  console.error("budget: превышен лимит lesson JS gzip");
  process.exit(1);
}
console.log("budget: OK");
