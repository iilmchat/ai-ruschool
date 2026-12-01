import { readdirSync, readFileSync, statSync } from "node:fs";
import { gzipSync } from "node:zlib";
import { fileURLToPath } from "node:url";

/**
 * Бюджет JS-бандла S-11a: сумма gzip всех чанков в dist/assets.
 * Запускать после `npm run build`; порог — 130 kB (JS gzip).
 */
const BUDGET_BYTES = Number(process.env.BUNDLE_BUDGET_BYTES ?? 130 * 1024);
const assetsDir = fileURLToPath(new URL("../dist/assets/", import.meta.url));

const files = readdirSync(assetsDir).filter((file) => file.endsWith(".js"));
if (files.length === 0) {
  console.error("budget: в dist/assets нет JS — сначала выполните npm run build");
  process.exit(1);
}

let total = 0;
const rows = files.map((file) => {
  const path = `${assetsDir}${file}`;
  const raw = readFileSync(path);
  const gzip = gzipSync(raw).length;
  total += gzip;
  return { file, raw: statSync(path).size, gzip };
});

rows.sort((a, b) => b.gzip - a.gzip);
for (const row of rows) {
  console.log(
    `${row.file}\t${(row.raw / 1024).toFixed(1)} kB\tgzip ${(row.gzip / 1024).toFixed(1)} kB`,
  );
}

const budgetKb = (BUDGET_BYTES / 1024).toFixed(0);
const totalKb = (total / 1024).toFixed(1);
console.log(`\nJS gzip total: ${totalKb} kB / ${budgetKb} kB (${files.length} chunks)`);

if (total > BUDGET_BYTES) {
  console.error("budget: превышен лимит JS gzip");
  process.exit(1);
}
console.log("budget: OK");
