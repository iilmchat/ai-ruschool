import { existsSync, readFileSync, statSync } from "node:fs";
import { resolve } from "node:path";
import { describe, expect, it } from "vitest";

const brandCss = readFileSync(resolve(process.cwd(), "src/styles/brand.css"), "utf-8");
const baseCss = readFileSync(resolve(process.cwd(), "src/index.css"), "utf-8");
const indexHtml = readFileSync(resolve(process.cwd(), "index.html"), "utf-8");
const fontsDir = resolve(process.cwd(), "public/brand/fonts");

const FONT_FILES = [
  "inter-cyrillic-400.woff2",
  "inter-latin-400.woff2",
  "inter-cyrillic-600.woff2",
  "inter-latin-600.woff2",
  "inter-cyrillic-700.woff2",
  "inter-latin-700.woff2",
  "montserrat-cyrillic-600.woff2",
  "montserrat-latin-600.woff2",
  "montserrat-cyrillic-700.woff2",
  "montserrat-latin-700.woff2",
  "manrope-cyrillic-500.woff2",
  "manrope-latin-500.woff2",
  "manrope-cyrillic-600.woff2",
  "manrope-latin-600.woff2",
];

function luminance(hex: string): number {
  const value = hex.replace("#", "");
  const channels = [0, 2, 4].map((offset) => {
    const channel = Number.parseInt(value.slice(offset, offset + 2), 16) / 255;
    return channel <= 0.03928 ? channel / 12.92 : ((channel + 0.055) / 1.055) ** 2.4;
  });
  return 0.2126 * channels[0] + 0.7152 * channels[1] + 0.0722 * channels[2];
}

function contrast(first: string, second: string): number {
  const [light, dark] = [luminance(first), luminance(second)].sort((a, b) => b - a);
  return (light + 0.05) / (dark + 0.05);
}

describe("бренд-токены S-17u", () => {
  it("содержит роли M3 светлой и тёмной темы", () => {
    expect(brandCss).toContain("--md-sys-color-primary: #6B38D4");
    expect(brandCss).toContain('[data-theme="dark"]');
    expect(brandCss).toContain("--md-sys-color-primary: #D0BCFF");
    expect(brandCss).toContain("@media (prefers-color-scheme: dark)");
    expect(brandCss).toContain("--md-sys-color-surface: #FEF7FF");
    expect(brandCss).toContain("--md-sys-color-surface: #15121B");
  });

  it("перепривязывает существующие --color-* к ролям M3", () => {
    for (const line of [
      "--color-primary: var(--md-sys-color-primary)",
      "--color-surface: var(--brand-surface)",
      "--color-ink: var(--md-sys-color-on-surface)",
      "--color-muted: var(--md-sys-color-on-surface-variant)",
      "--color-line: var(--md-sys-color-outline)",
      "--color-accent: var(--md-sys-color-tertiary)",
      "--color-danger: var(--md-sys-color-error)",
      "--color-focus: var(--md-sys-color-primary)",
    ]) {
      expect(baseCss).toContain(line);
    }
  });

  it("задаёт шрифтовые стеки без сетевых запросов", () => {
    expect(baseCss).toContain('"Inter"');
    expect(baseCss).toContain("--font-heading:");
    expect(baseCss).toContain('"Montserrat"');
    expect(baseCss).toContain("font-family: var(--font-heading)");
    expect(brandCss).not.toContain("@import url(http");
    expect(baseCss).not.toContain("@import url(http");
  });

  it("соблюдает контраст AA для ключевых пар", () => {
    // light: primary/on-primary, surface/on-surface, outline/surface
    expect(contrast("#6B38D4", "#FFFFFF")).toBeGreaterThanOrEqual(4.5);
    expect(contrast("#F8F1FE", "#1D1A23")).toBeGreaterThanOrEqual(4.5);
    expect(contrast("#F8F1FE", "#494454")).toBeGreaterThanOrEqual(4.5);
    expect(contrast("#F8F1FE", "#7B7486")).toBeGreaterThanOrEqual(3);
    // dark
    expect(contrast("#D0BCFF", "#3C0091")).toBeGreaterThanOrEqual(4.5);
    expect(contrast("#1D1A23", "#E7E0ED")).toBeGreaterThanOrEqual(4.5);
    expect(contrast("#1D1A23", "#CBC3D7")).toBeGreaterThanOrEqual(4.5);
    expect(contrast("#1D1A23", "#958EA0")).toBeGreaterThanOrEqual(3);
  });
});

describe("self-hosted шрифты S-23a", () => {
  it("объявляет @font-face для Inter/Montserrat/Manrope с swap и unicode-range", () => {
    expect(baseCss.match(/@font-face/g)).toHaveLength(14);
    expect(baseCss.match(/font-display: swap/g)).toHaveLength(14);
    expect(baseCss).toContain('font-family: "Inter"');
    expect(baseCss).toContain('font-family: "Montserrat"');
    expect(baseCss).toContain('font-family: "Manrope"');
    expect(baseCss).toContain("unicode-range: U+0301, U+0400-045F");
    expect(baseCss).toContain("U+0000-00FF");
    for (const file of FONT_FILES) {
      expect(baseCss).toContain(`/brand/fonts/${file}`);
    }
  });

  it("хранит woff2 и OFL-лицензии в public/brand/fonts", () => {
    for (const file of FONT_FILES) {
      const path = resolve(fontsDir, file);
      expect(existsSync(path), file).toBe(true);
      expect(statSync(path).size, file).toBeGreaterThan(1000);
    }
    for (const license of [
      "OFL.txt",
      "OFL-Inter.txt",
      "OFL-Montserrat.txt",
      "OFL-Manrope.txt",
    ]) {
      expect(existsSync(resolve(fontsDir, license)), license).toBe(true);
    }
    expect(readFileSync(resolve(fontsDir, "OFL-Inter.txt"), "utf-8")).toContain(
      "SIL OPEN FONT LICENSE",
    );
  });

  it("preload-ит Inter 400 и Montserrat 700 без внешних font-доменов", () => {
    expect(indexHtml).toContain(
      'href="/brand/fonts/inter-cyrillic-400.woff2"',
    );
    expect(indexHtml).toContain(
      'href="/brand/fonts/montserrat-cyrillic-700.woff2"',
    );
    expect(indexHtml.match(/rel="preload"/g)).toHaveLength(2);
    expect(indexHtml.match(/crossorigin/g)).toHaveLength(2);
    expect(indexHtml).not.toContain("fonts.googleapis.com");
    expect(indexHtml).not.toContain("fonts.gstatic.com");
    expect(baseCss).not.toContain("fonts.googleapis.com");
    expect(baseCss).not.toContain("fonts.gstatic.com");
  });
});
