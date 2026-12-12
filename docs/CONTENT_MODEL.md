# CONTENT_MODEL — учебник → интерактивный урок

**Обновлено:** 2026-11-30 (S-00)
**Статус:** источник истины по контент-модели (RULES § 1).
**Схема:** [`content/schema/lesson.v1.schema.json`](../content/schema/lesson.v1.schema.json)
**Пример:** [`content/math/grade-01/unit-01/lesson-01.json`](../content/math/grade-01/unit-01/lesson-01.json)
**Связанные документы:** [development/ARCHITECTURE.md](development/ARCHITECTURE.md) (ADR-002/003) · [development/SPEC.md](development/SPEC.md) § 4

---

## § 1. Конвейер

```text
1. АНАЛИЗ (Lead/аналитик)
   ФРП (в составе ФООП) + учебник ФПУ → карта тем класса → юниты → уроки.
   ФРП задаёт разделы, часы и планируемые результаты; учебник — источник ТЕМ
   и ПОРЯДКА, не текст (KI-002: лицензии).

2. АВТОРСТВО (методист / контент-агент)
   Урок = theory-блоки + примеры + exercises (классные) + homework (домашние).
   Формулировки задач — собственные. Библиография — textbookRefs.

3. ВАЛИДАЦИЯ (CI, S-02)
   JSON Schema lesson.v1 + pydantic + метод-линты:
   - каждый exercise имеет check-спецификацию и points;
   - правильный ответ не раскрыт в prompt/options;
   - hints — лестница (не меньше 1 для medium/hard);
   - estimatedMinutes реалистичен; id уникальны в уроке.

4. РЕВЬЮ (методист, статус review)
   Педагогическая корректность, возрастная адекватность, отсутствие ошибок.

5. ПУБЛИКАЦИЯ (статус published)
   Импорт в БД (CLI/seed) → раздача классам через assignments.

6. ВЕРСИОНИРОВАНИЕ
   Контент в git; schemaVersion в файле; изменения — через PR + ревью.
```

## § 2. Структура урока (lesson.v1)

| Поле | Тип | Назначение |
| :--- | :--- | :--- |
| `schemaVersion` | const 1 | версия схемы |
| `id` | string (kebab-case) | стабильный id урока (`math-g1-u1-l01`) |
| `subject` | enum | math/russian/literature/geography/informatics/physics/english/spanish/chinese/french/german |
| `grade` | int 1..11 | класс |
| `unit` | string | технический slug юнита (kebab-case, латиница; ученику не показывается) |
| `title` | string | тема урока — формулировка учебника/ФРП (RU), см. § 2.4 |
| `objectives` | string[] | цели («ученик научится…») |
| `programRefs` | object[] | привязка к ФООП/ФРП: `foop`, `frp*`, `section*`, `topic`, `hours`, `plannedResults` (см. § 2.3) |
| `textbookRefs` | object[] | библиография: `title*`, `authors*`, `publisher*`, `line*`, `level*`, `edition*`, `parts*`, `sections[]*`, `year` (уточняется), `pages` (ориентировочно) |

**§ 2.1. Линия, уровень, издание (METHODOLOGY).** С 2026-12-01 (решение Lead):
- `line` — линия ФПУ: `moro`, `peterson`, `vilenkin`, `dorofeev-peterson`,
  `makarychev`, `atanasyan`, `vysotsky`, `alimov`, `other`;
- `level` — `base|advanced` (базовая/углублённая линия);
- `edition` — издание словами («15-е издание, переработанное»), `parts` — число частей;
- `sections` — **основной локатор** (разделы/темы учебника); `pages` — ориентировочно,
  уточняется по печатному экземпляру при методической приёмке;
- карта линий ФПУ 2026/27 и правила выбора — [METHODOLOGY.md](METHODOLOGY.md).
| `estimatedMinutes` | int | ориентировочная длительность |
| `blocks` | block[] | теория/примеры/заметки/медиа/фигуры (порядок = порядок показа) |
| `exercises` | exercise[] | классные задания (в плеере) |
| `homework` | exercise[] | домашние задания (отдельная выдача) |

**block:** `{ type: theory|example|note|media|figure, content: string (Markdown), mediaUrl?, figure? }`.

**§ 2.2. Математика в тексте и фигуры (ADR-012).**
- Формулы — в Markdown: `$...$` inline, `$$...$$` display; рендер KaTeX
  (`htmlAndMathml` — доступно скринридерам) во ВСЕХ текстовых полях:
  blocks, prompt, options, hints, solutionSteps, feedback.
- Фигуры — блок `type: "figure"` с декларативной спекой (`function_plot`,
  `coordinate_points`, `number_line`, `triangle`, `angle`, `parallel_lines`,
  `bar_chart`, `histogram`, `polygon`, `circle`); `alt`/`desc` — обязательны по
  методике; `expr` вычисляется ограниченным парсером (без eval) только для
  отображения.
- **v1.3 (S-16i-b):** `polygon` — `vertices` (≥3 пар `[x,y]`), `labels`
  (длина = числу вершин), `marks`, `closed` (default true); `circle` — `center`
  `[x,y]`, `radius` > 0, `arc` `{startDeg,endDeg}` (0 ≤ start < end ≤ 360),
  `points` на/внутри окружности, `labels`. Координаты — абстрактные единицы,
  рендер подгоняет viewBox. `schemaVersion` остаётся 1 (аддитивно).
- `figure.marks` (S-16d, KI-022 Fixed): `right_angle:<vertex>` / `right_angle`,
  `equal:<n>:<seg>,<seg>` (1–3 засечки), `parallel:<seg>,<seg>` (шевроны);
  неизвестные/невалидные — текст (обратная совместимость).
- Валидатор: баланс `$`/`$$`; валидность figure-спеки (S-12b, S-16i-b); линты
  `matching` (уникальные `left`/`right`, ≥2 пар — S-16h).

**§ 2.3. Привязка к ФООП/ФРП (`programRefs`).** С 2026-12-12 (additive):
- `foop` — документ уровня: «ФОП НОО (приказ № 372 от 18.05.2023)» и т. п.;
- `frp` — федеральная рабочая программа: «Математика. 5–9 классы (базовый уровень)»;
- `section` — **основной локатор**: раздел ФРП из тематического планирования
  ([PROGRAM-MAPPING.md](PROGRAM-MAPPING.md));
- `topic` — тема/подраздел внутри раздела (уточнение);
- `hours` — часы раздела по ФРП (не путать с `estimatedMinutes` урока);
- `plannedResults` — планируемые результаты ФРП: `personal` (личностные),
  `meta` (метапредметные), `subject` (предметные). На уровне урока достаточно
  кодов/кратких формулировок; полный перечень — на уровне курса.
- `programRefs` опционален в схеме (обратная совместимость), но обязателен по
  методике для новых и пересматриваемых уроков; покрытие контролирует
  `scripts/frp_coverage.py`.
- Сумма часов разделов и резерва равна годовому числу часов ФРП — см.
  [`content/program/frp-matrix.json`](../content/program/frp-matrix.json).

**§ 2.4. Визуальные названия уроков и разделов.** Ученик должен видеть те же
формулировки, что в учебнике выбранной линии (оглавление, параграф), а не
внутренние slug'и и не пересказ:
- `title` урока — формулировка параграфа/темы учебника; не перефразировать и
  не переводить. Нумерация и страницы живут в `textbookRefs`, а не в `title`.
- Название юнита в UI берётся из `CANONICAL_UNITS`/`ADVANCED_CANONICAL_UNITS`
  (`backend/domains/content/catalog.py`) и должно совпадать с крупным разделом
  учебника. `unit` — только технический ключ (латиница, kebab-case).
- Уровень `base`/`advanced` и номер класса показывает интерфейс: в названии не
  нужны ни «(углублённо)», ни «Углублённая …», ни «Алгебра 10».
- Проверка: `python scripts/naming_audit.py --check` (в CI) — падает на
  fallback на английский slug, отсутствие кириллицы и дубликаты названий;
  расхождения с `textbookRefs[].sections` печатает как «парафраз» для
  метод-ревью.
- Новый или переименовываемый урок: сверить `title` и название раздела с
  оглавлением учебника ([METHODOLOGY.md](METHODOLOGY.md) § 3); без книги
  формулировку не выдумывать.

## § 3. Типы заданий и check-спецификации

| type | Ответ ученика | check | Пример |
| :--- | :--- | :--- | :--- |
| `single_choice` | selectedIndex | `{kind:"choice", correctIndex}` | «Сколько будет 3+4?» |
| `multi_choice` | selectedIndexes[] | `{kind:"choice_set", correctIndexes[]}` | «Выбери все примеры с ответом 6» |
| `numeric_input` | value (строка/число) | `{kind:"numeric", value, tolerance?}` | «7−2=?» |
| `fraction` | numerator/denominator | `{kind:"fraction", numerator, denominator, requireSimplified?}` | дроби со 2 класса |
| `ordering` | order[] | `{kind:"order", correctOrder[]}` | «Расставь числа по порядку» |
| `matching` | pairs[][] | `{kind:"matching", correctPairs[][]}` | «Соедини пример и ответ» |
| `text_input` | text | `{kind:"text", accepted[], normalize:"lower_trim"\|"lower_trim_strip_punct"}` | русский язык (S-17, ADR-013) |
| `expression` | expr | `{kind:"expression", equivalentTo, variables?}` | алгебра 7+ (CAS, S-15, KI-005) |
| `manual_review` | загрузка файла | `{kind:"manual"}` | рукописная работа → ревью учителя (ADR-006) |

**Общие поля exercise:** `id`, `type`, `prompt`, `points` (default 1),
`difficulty` (easy/medium/hard), `hints[]` (лестница), `solutionSteps[]`
(раскрываются после finish), плюс поля типа (`options`, `items`, `pairs`).

**Правила engine (ADR-003):**
- numeric — `decimal.Decimal`, tolerance по умолчанию 0; запятая/точка нормализуются;
- fraction — `fractions.Fraction`, эквивалентность 1/2 = 2/4 (если requireSimplified=false);
- choice_set — порядок не важен, частичный балл пропорционален;
- matching/ordering — частичный балл за верные позиции;
- текст — нормализация регистра/пробелов/ё-е по политике предмета; для
  `subject: russian` **ё ≡ е**; `normalize` ∈ `{lower_trim, lower_trim_strip_punct}`
  (default `lower_trim`); `lower_trim_strip_punct` убирает `.,!?;:—–«»"()`,
  дефис и мягкий знак значимы; пунктуация проверяется **без** strip; `accepted`
  ≤ 20 вариантов, нормализованные варианты уникальны; открытые ответы
  (сочинение/изложение) — `manual_review`, не `text`; regex/NLP в MVP нет (KI-027);
- **никакого eval** пользовательского ввода; sympy — с лимитами длины/глубины/таймаута.

## § 4. Баллы, подсказки, вердикты

- `points` — максимум за задание; вердикт `correct|incorrect|partial`.
- Лестница подсказок: каждая использованная подсказка снижает балл
  (политика: −25% за подсказку, не ниже 0; фиксируется в `hints_used`).
- `solutionSteps` — показ только после завершения попытки (политика урока).
- Домашние задания: те же типы, но выдача через assignment с `due_at`;
  загрузка рукописного решения — альтернатива автопроверяемым типам.
- `manual_review`: входит в сумму баллов урока, но **без автовердикта** — вердикт
  выносит учитель (ADR-006); подсказки к нему не снижают балл автоматически.
  Методический минимум для 1 класса: ровно один `manual_review` в домашнем
  задании каждого урока (зафиксировано по S-10).

## § 5. Именование и размещение

```text
content/
├── schema/lesson.v1.schema.json
└── <subject>/grade-<NN>/unit-<NN>/lesson-<NN>.json
    пример: content/math/grade-01/unit-01/lesson-01.json
```

- `id` урока: `<subject>-g<grade>-u<unit>-l<NN>` (math-g1-u1-l01).
- `id` задания: `ex-<NN>` (уникален в уроке); в homework — `hw-<NN>`.
- Slug юнита — латиница kebab-case; title — русский.
- Медиафайлы — `content/<subject>/grade-NN/assets/` (или CDN позже); в уроке — относительная ссылка.

**Канонические slug'и юнитов математики 1 класса** (S-10; использовать в S-05 и
импорте без переименований): `numbers-1-10`, `numbers-11-20`,
`addition-subtraction-20`, `measurements`.
**2 класс** (S-16a): `numbers-to-100`, `addition-subtraction-100`,
`multiplication-division`, `measurements-geometry`.
**3 класс** (S-16b): `numbers-100-review`, `table-multiplication`,
`off-table-multiplication`, `numbers-to-1000`.
**4 класс** (S-16c): `numbers-1000-review`, `multiply-divide-single-digit`,
`numbers-above-1000`, `quantities-geometry-4`.
**5 класс** (S-16e): `natural-numbers`, `addition-subtraction-natural`,
`multiplication-division-natural`, `fractions`.
**7 класс, алгебра** (S-13): `expressions`, `equations`, `linear-function`.
**7 класс, геометрия/вероятность** (S-15a): `initial-geometry`, `triangles`,
`parallel-lines`, `triangle-relations`, `constructions`,
`descriptive-statistics`, `random-variability`, `probability`.

## § 6. Расширение на новые предметы

1. Новый тип задания → новый чекер в engine + расширение схемы (новая версия
   схемы или backward-compatible поля) + golden-тесты.
2. Предметная специфика — [ROADMAP.md](ROADMAP.md) § 3.
3. Открытые ответы (сочинения/эссе) — `manual_review`-тип: вердикт выносит
   учитель (или LLM-ассистент позже), никогда детерминированный автовердикт.
