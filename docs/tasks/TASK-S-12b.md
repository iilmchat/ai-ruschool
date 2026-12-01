# TASK S-12b — Math rendering platform: KaTeX + figure-блоки (SVG)

**Статус:** ✅ Выполнена (отчёт: [S-12b-2026-12-01.md](../sprint-reports/S-12b-2026-12-01.md))
**Владелец:** UI · **Зависимости:** S-11a ✅ (a11y/перф), контракт v1.2 уже в main
**Отчёт:** [S-12b-2026-12-01.md](../sprint-reports/S-12b-2026-12-01.md)
**Коммит/ветка:** feat/s-12b-math-render (worktree ai-ruschool-ui)

## Текст задачи (скопировать агенту)

Ты — UI-агент проекта ai-ruschool. Рабочая директория: C:\Projects\AI\ai-ruschool-ui (git). Ветку создай сам при старте: `git checkout -b feat/s-12b-math-render origin/main` — и больше не переключай.

ВАЖНО (RULES §5.9): основной worktree C:\Projects\AI\ai-ruschool — не трогать (только читать). Dev-стек ruschool-* — для real-smoke; свой dev :3220, e2e :3221.

Сначала прочитай: docs/development/ARCHITECTURE.md **ADR-012**, docs/CONTENT_MODEL.md **§ 2.2**, content/schema/lesson.v1.schema.json (блок `figure`, v1.2), docs/development/RULES.md (§7 отчёт, §9 гейты), docs/tasks/TASK-S-12b.md; код S-08/S-09 (frontend/src/features/lesson, shared/api/lessonTypes.ts), отчёт S-11a (a11y-правила и бюджеты).

Задача S-12b:
1. **KaTeX**: подключи `katex` + `remark-math` + `rehype-katex` + `rehype-sanitize`; сделай единый компонент `MarkdownMath` и используй его во ВСЕХ текстовых полях: blocks (theory/example/note), `prompt`, `options`, `hints`, `solutionSteps`, `feedback`. KaTeX: `output: "htmlAndMathml"` (a11y). Некорректный TeX не должен ронять урок — fallback: показать исходный текст + console.warn.
2. **Перф**: KaTeX JS+CSS — только async-чанк маршрутов урока; бюджеты: main ≤130 KB gz, lesson-chunk ≤160 KB gz (проверка в сборке/тесте).
3. **FigureBlock**: React-компонент, рендер `figure` из lesson.v1 v1.2 в SVG для 8 kinds: `function_plot`, `coordinate_points`, `number_line`, `triangle`, `angle`, `parallel_lines`, `bar_chart`, `histogram`. Сетка/оси, подписи, точки; `alt`/`desc` → `<title>/<desc>` (a11y); print-CSS (SVG не разрывается, читаемо в ч/б).
4. **Безопасный парсер expr** (для function_plot): собственный tokenizer + shunting-yard; разрешено: `+ - * / ^ ( )`, `x`, числа, `sin cos tan sqrt abs`, `pi`, `e`; функции — в радианах; запрещено всё остальное (никакого `eval`/`new Function`); лимит длины выражения (256) и числа точек (200); при ошибке — плашка «не удалось построить график», урок не падает.
5. **Фикстура**: в мок-фикстуре урока (frontend/src/shared/api/mock/) добавь 2–3 figure-блока (линейная функция, треугольник, гистограмма) и формулы в prompt/options — для тестов и e2e. `content/` НЕ менять.
6. **Тесты**: Vitest — парсер (границы, мусор, отказ eval), рендер каждого kind (snapshot), fallback TeX; e2e — урок с формулами и фигурами: рендер, axe 0 critical, клавиатура не ломается; опционально скриншот-базлайн фигуры.
7. Доки: CHANGELOG [Unreleased] (S-12b), отчёт S-12b по RULES §7.

Git/доки: conventional commits; в main не коммитить и не пушить; ветку не переключать. Push feat/s-12b-math-render разрешён. НЕ редактируй: backend/, content/, compose/.github/scripts, deploy/ (чужие зоны), ARCHITECTURE/RULES/SPEC/CONTENT_MODEL (Lead; предложения — в отчёте). Финал: отчёт docs/sprint-reports/S-12b-YYYY-MM-DD.md; отметь docs/tasks/TASK-S-12b.md: Статус ✅ + отчёт + ветка. Русский язык UI/доков; латиница идентификаторов; секреты не коммитить.

DoD: tsc 0; Vitest зелёный; build OK с бюджетами; e2e зелёный; axe 0 critical на уроке с формулами/фигурами; KaTeX рендерит `$...$` и `$$...$$`; figure-блоки всех 8 kinds рендерятся; expr-парсер без eval (тест на отказ); fallback не роняет урок; CHANGELOG+отчёт; TASK-S-12b ✅.

Финальный ответ Lead: (1) пути, (2) гейты (команды+цифры, бюджеты), (3) блокеры/KI, (4) отчёт и ветка.
