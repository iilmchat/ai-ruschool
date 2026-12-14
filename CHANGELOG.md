# Changelog

Все значимые изменения проекта ai-ruschool документируются в этом файле.

Формат основан на [Keep a Changelog](https://keepachangelog.com/ru/1.1.0/).
Проект придерживается [Semantic Versioning](https://semver.org/lang/ru/).

Типы изменений:
- **Added** — новая функциональность
- **Changed** — изменения в существующей функциональности
- **Deprecated** — функции, помеченные как устаревшие
- **Removed** — удалённая функциональность
- **Fixed** — исправления
- **Security** — исправления уязвимостей и утечек
- **Documented** — задокументированные ограничения и решения

---

## [Unreleased]

### Added
- **Sprint S-26 (тип задания `code`, Python MVP; BackEnd):**
  - `lesson.v1` аддитивно: `exercise.type:"code"`,
    `check.kind:"code"` `{language:"python", tests:[{stdin?,expectedStdout}],
    timeoutS?}`; 1–5 тестов, stdin/expectedStdout ≤2000, timeoutS 1–5;
  - pydantic `ExerciseType`/`CheckKind`/`CheckSpec`/`CodeTest` + валидатор
    контента (code-поля только для kind=code, type=code);
  - attempts: ответ `{code≤20 КБ}` проверяется через sandbox по каждому
    stdout-тесту; нормализация CRLF→LF/trailing whitespace; только
    correct/incorrect, timeout/truncated → incorrect, недоступность → 503
    `sandbox_unavailable`; rate-limit 10/мин;
  - `expectedStdout` не раскрывается до finish (`correctAnswer` — список
    ожидаемых stdout); код/stdout/stderr не в логах/аудите;
    `/lessons/{id}/check` для code → 422 (проверка в попытке);
  - runner принимает `timeoutS` (1–5); тесты на fake sandbox, SPEC §6/§7,
    CHANGELOG, отчёт, TASK-S-26 ✅.
- **ФООП/ФРП как источник истины (P0, контент-методист):**
  - `lesson.v1` аддитивно: `programRefs[]` (`foop?`, `frp`, `section`, `topic?`,
    `hours?`, `plannedResults?`), pydantic `ProgramRef`/`PlannedResults`;
    932 урока валидны, пример — `math/grade-01/unit-01/lesson-01.json`;
  - `content/program/frp-matrix.json` — годовые часы ФРП по 4 предметам
    (36 классов), разделы только при `sectionsStatus: ok`, иначе `todo`;
  - `docs/PROGRAM-MAPPING.md`, скрипты `scripts/program_mapping.py` и
    `scripts/frp_coverage.py --check`.
- **Визуальные названия как в учебнике (F-13, KI-030):**
  - правило в `docs/CONTENT_MODEL.md` § 2.4 и `docs/METHODOLOGY.md` § 2 п. 5:
    `title` урока и название юнита повторяют оглавление учебника, slug —
    технический, уровень показывает UI;
  - из advanced-названий юнитов убраны суффикс «(углублённо)», префикс
    «Углублённая» и номер класса («Алгебра 10» → «Алгебра»);
  - `scripts/naming_audit.py --check` (CI): fallback на английский slug,
    отсутствие кириллицы, дубликаты названий; парафразы — отчёт для ревью.
### Changed
- **dev-стенд:** `web` монтирует `content/` (mock-фикстуры уроков) и работает
  с реальным API (`VITE_API_MODE=real`), а не со встроенными mock-данными;
- **локализация UI:** `mastery` → «освоение», `AI`/`LLM` → «ИИ», `email` →
  «почта», `Base URL` → «Базовый адрес», `Actor ID` → «Автор», `meta` →
  «Данные», `soft delete` → «мягкое удаление»;
- **названия модулей:** для базовой математики 2–11, русского языка и
  литературы заданы русские названия вместо slug-фолбэка (`Divisibility`,
  `Fractions 6`, `Linear function` и т.п.);
- **формулы:** `$...$` в названиях уроков рендерится KaTeX (каталог, курс,
  урок, прогресс, дашборд, задания); для «Соедини пары» добавлен выпадающий
  список с KaTeX-вариантами (`MathSelect`), KaTeX грузится лениво.

### Fixed
- **контент:** русский язык 11 класс — `librarian` заменено на «библиотекаря»;
- **прогресс:** подпись «Освоение» больше не показывает сырой шаблон
  `{percent}`; шапка аудита — «Автор» вместо `actorId`;
- **плеер урока:** задания `text_input`, `expression` и `fraction` получили
  поля ввода (раньше показывали «Сначала выбери или введи ответ»);
- **KaTeX:** санитайзер больше не вырезает SVG-радикал — `\sqrt{x}`
  отображается как корень, а не как `x` (иначе в задании «выбери линейную
  функцию» оказывалось два визуально верных варианта);
- **ручная работа:** подсказка сообщает, что файл уходит учителю в очередь
  проверки (отправка уже работает);
- **числовой луч:** дробные отметки `\frac{a}{b}` больше не отбрасываются —
  на луче видны 1/4, 1/2, 3/4, а не только 0 и 1;
- **function_plot:** парсер поддерживает `log`, `ln`, `lg`, `exp` — график
  логарифма на уроках 11 класса строится (было «Не удалось построить график»);
- **география 7 класс:** сравнение высочайших и низких точек Африки и
  Северной Америки оформлено диаграммой высот вместо абстрактных точек
  на осях x/y (было «не похоже на карту»);
- **математика 3 класс:** схема «12 групп по 4» переделана в понятную
  диаграмму: 1 группа — 4, 6 групп — 24, 12 групп — 48;
- **математика, аудит диаграмм:** проверены все 90 столбчатых диаграмм и
  20 гистограмм; в моделях дробей подписи вида `3/8` с числом «3» заменены
  на «3 доли из 8» (и аналогично для 2/7, 7/9, 1/4, процентов от 80);
  в схемах «было/стало», проверки деления/умножения и умножения по частям
  добавлены недостающие величины (добавили, убрали, группы, итог).

## [1.5.0] — 2026-12-09

**Пятнадцатый релиз: география 5–9 (115 уроков) и песочница кода.**

### Added
- **S-24b (контент: география 6 класс, 20 уроков):**
  - `content/geography/grade-06/unit-01/` — `geo-g6-u1-l01..l05`
    (`geo6-shell`): географическая оболочка, её свойства, круговороты,
    природные комплексы, итог;
  - `unit-02/` — `geo-g6-u2-l01..l05` (`geo6-zones`): природные зоны,
    широтная зональность, высотная поясность, адаптации, итог;
  - `unit-03/` — `geo-g6-u3-l01..l05` (`geo6-population`): население
    и размещение, расы и народы, языки и религии, урбанизация, итог;
  - `unit-04/` — `geo-g6-u4-l01..l05` (`geo6-maps-regions`): карты,
    масштаб, координаты, регионы и столицы, итог;
  - 180 заданий (100 классных + 80 домашних), 312 баллов;
    `single_choice` — 40, `multi_choice` — 33, `ordering` — 19,
    `matching` — 20, `text_input` — 20, `numeric_input` — 28,
    `manual_review` — 20;
    20 схем с `alt`/`desc` (`polygon` — 6, `bar_chart` — 11,
    `coordinate_points` — 3);
  - textbookRefs: «География: 5-6-е классы: учебник; 12-е издание,
    переработанное», Алексеев А.И., Николина В.В., Липкина Е.К.
    и другие, `line: "alekseev"`, `level: "base"`;
  - валидатор: **837 уроков** (817 + 20; S-24a в этом worktree не влит;
    после вливания S-24a ожидается 857).
- **Sprint S-25 (песочница исполнения Python-кода, ADR-016; BackEnd/Infra):**
  - `sandbox/` — отдельный runner (FastAPI, `POST /run`): non-root,
    read-only rootfs, tmpfs `/tmp`, внутренняя сеть без egress, без
    docker.sock; RLIMIT_CPU 3 с, AS 256 МБ, NPROC 32, timeout 5 с, вывод
    ≤16 КБ (`truncated`), пустой env, cwd во временном каталоге;
  - compose: сервис `sandbox` (`ruschool-sandbox`) в `sandbox-net`
    (`internal: true`), без публикации портов, healthcheck; backend получает
    `SANDBOX_URL=http://sandbox:8000`; `docker.sock` не монтируется;
  - backend `domains/sandbox/`: `POST /api/v1/sandbox/run` (student, свой
    attempt/assignment → иначе 403), лимит кода 20 КБ, rate-limit 10/мин,
    таймаут 8 с, 503 `sandbox_unavailable`, аудит `sandbox.run` без
    кода/stdout/stderr; ответ `{stdout,stderr,exitCode,durationMs,truncated}`;
  - тесты на fake runner (без docker): BOLA/404/422/429/503, truncate,
    exitCode, caplog без кода; runner-тесты на лимиты/truncate/timeout;
  - SPEC §6/§7, CONTRIBUTING §5.2, отчёт, TASK-S-25 ✅.
- (пустая секция — изменения следующего релиза)

## [1.4.0] — 2026-12-08

**Четырнадцатый релиз: advanced 1–11, 817 уроков; advanced-план M1 закрыт.**

### Changed
- **M14 (методист): сверка `textbookRefs` с ФПУ 2026/27 (KI-017).**
  - `pages` во всех 725 уроках заменены на явную пометку
    «нет точных страниц (см. sections)»: диапазоны были ориентировочными,
    основной локатор — `sections`.
  - Приведены к официальным записям ФПУ: Моро 1 кл. (название/авторы),
    Моро 3 кл. (14-е изд.), Макарычев 8 кл. (16-е изд.), Ладыженская 6 кл.
    (5-е изд., авторы), Коровина 5/7/8 кл. (14/13/12-е изд.), авторы
    литературы 6/9, Канакина 1 кл. (1 часть).
  - Сняты издания, не указанные в ФПУ (Алимов 10–11, Атанасян 10–11,
    Лебедев 10, геометрия 9 «технологический прорыв»).
  - KI-017 переведён в «Fixed (частично)»: остаток — Гольцова 10–11,
    Ладыженская 8–9, Лебедев 11, вероятность 10–11 (требует решения Lead).

### Added
- **S-24e (контент: география 9 класс, 25 уроков):**
  - `content/geography/grade-09/unit-01/` — `geo-g9-u1-l01..l05`
    (`geo9-economy`): хозяйство, отрасли, ТЭК, металлургия, машиностроение;
  - `unit-02/` — `u2-l01..l05` (`geo9-regions`): Центральная Россия,
    Северо-Запад, Поволжье, Урал, Сибирь и Дальний Восток;
  - `unit-03/` — `u3-l01..l05` (`geo9-transport`): транспортная система,
    железнодорожный и автомобильный, водный и воздушный транспорт,
    связь и логистика, итог;
  - `unit-04/` — `u4-l01..l05` (`geo9-ecology`): экология, устойчивое
    развитие, ООПТ, климат и энергетика, итог;
  - `unit-05/` — `u5-l01..l05` (`geo9-project`): выбор темы, план и
    источники, анализ данных, оформление и защита, рефлексия;
  - 225 заданий (125 классных + 100 домашних), 325 баллов; `matching` — 50,
    `multi_choice` — 50, `text_input` — 50, `manual_review` — 25,
    `single_choice` — 24, `ordering` — 14, `numeric_input` — 12;
  - фигуры-схемы (карты не поддерживаются, ADR-012): `bar_chart` — 1;
  - `textbookRefs`: «География: 9-й класс: учебник; 11-е издание,
    переработанное», Алексеев А.И., Николина В.В., Липкина Е.К. и другие,
    Просвещение, `line: alekseev`, `level: base` (ФПУ 1.1.2.11.1.4);
  - 5 юнитов 9 класса; всего **932 урока**; валидатор зелёный.
- **S-24d (контент: география 8 класс, 25 уроков):**
  - `content/geography/grade-08/unit-01/` — `geo-g8-u1-l01..l05`
    (`geo8-space`): географическое положение, границы, часовые пояса,
    регионы, итог;
  - `unit-02/` — `u2-l01..l05` (`geo8-relief-climate`): рельеф и геология,
    климат, климатические пояса и сезоны, опасные явления, итог;
  - `unit-03/` — `u3-l01..l05` (`geo8-waters-soils`): внутренние воды,
    почвы, ресурсы и размещение, водные проблемы, итог;
  - `unit-04/` — `u4-l01..l05` (`geo8-zones`): природные зоны, высотная
    поясность, экология, ООПТ, итог;
  - `unit-05/` — `u5-l01..l05` (`geo8-population`): население, размещение,
    урбанизация, миграции, итог;
  - 225 заданий (125 классных + 100 домашних), 326 баллов; `matching` — 51,
    `multi_choice` — 49, `text_input` — 49, `manual_review` — 25,
    `single_choice` — 19, `numeric_input` — 18, `ordering` — 14;
  - фигуры-схемы (карты не поддерживаются, ADR-012): `bar_chart` — 1,
    `coordinate_points` — 1, `polygon` — 1;
  - `textbookRefs`: «География: 8-й класс: учебник; 12-е издание,
    переработанное», Алексеев А.И., Николина В.В., Липкина Е.К. и другие,
    Просвещение, `line: alekseev`, `level: base` (ФПУ 1.1.2.11.1.3);
  - 5 юнитов 8 класса; всего **907 уроков**; валидатор зелёный.
- **S-24c (контент: география 7 класс, 25 уроков):**
  - `content/geography/grade-07/unit-01/` — `geo-g7-u1-l01..l05`
    (`geo7-africa`): рельеф, климат, воды, природные зоны, население и хозяйство;
  - `unit-02/` — `u2-l01..l05` (`geo7-australia-antarctica`): Австралия
    (природа, население), Океания, Антарктида, сравнение материков;
  - `unit-03/` — `u3-l01..l05` (`geo7-south-america`): рельеф, климат,
    Амазония, население, страны;
  - `unit-04/` — `u4-l01..l05` (`geo7-north-america`): рельеф, климат,
    природные зоны, население, страны;
  - `unit-05/` — `u5-l01..l05` (`geo7-eurasia`): Европа, Азия,
    природа и население, регионы, итоговая связка;
  - 225 заданий (125 классных + 100 домашних), 321 балл; `text_input` — 50,
    `multi_choice` — 48, `matching` — 46, `single_choice` — 26,
    `manual_review` — 25, `numeric_input` — 22, `ordering` — 8;
  - фигуры-схемы (карты не поддерживаются, ADR-012): `coordinate_points` — 2,
    `bar_chart` — 2;
  - `textbookRefs`: «География: 7-й класс: учебник; 11-е издание,
    переработанное», Алексеев А.И., Николина В.В., Липкина Е.К. и другие,
    Просвещение, `line: alekseev`, `level: base` (ФПУ 1.1.2.11.1.2);
  - 5 юнитов 7 класса; всего **882 урока**; валидатор зелёный.
- **S-24a (контент: география 5 класс, 20 уроков):**
  - `content/geography/grade-05/unit-01/` — `geo-g5-u1-l01..l05`
    (`geo5-earth-universe`): Земля во Вселенной, форма и размеры, вращения,
    пояса освещённости, ориентирование;
  - `unit-02/` — `geo-g5-u2-l01..l05` (`geo5-lithosphere`): строение Земли,
    рельеф, горы и равнины, полезные ископаемые, движения литосферы;
  - `unit-03/` — `geo-g5-u3-l01..l05` (`geo5-hydrosphere`): Мировой океан,
    воды суши, реки и озёра, ледники, круговорот воды;
  - `unit-04/` — `geo-g5-u4-l01..l05` (`geo5-atmosphere-biosphere`):
    атмосфера, погода и климат, биосфера, природные зоны, человек и природа;
  - 180 заданий (100 классных + 80 домашних), 248 баллов; `text_input` — 40,
    `single_choice` — 31, `matching` — 28, `multi_choice` — 24,
    `numeric_input` — 20, `manual_review` — 20, `ordering` — 17;
  - фигуры-схемы (карты декларативно не поддерживаются, ADR-012):
    `bar_chart` — 2, `circle` — 1, `coordinate_points` — 1, `polygon` — 1;
  - `textbookRefs`: «География: 5-6-е классы: учебник; 12-е издание,
    переработанное», Алексеев А.И., Николина В.В., Липкина Е.К. и другие,
    Просвещение, `line: alekseev`, `level: base` (ФПУ 1.1.2.11.1.1);
  - предмет `geography` впервые: 4 юнита 5 класса; всего **837 уроков**;
    валидатор зелёный.
- **M17 (контент: advanced 9, functions + probability, 12 уроков):**
  - `content/math/grade-09/unit-12/` — `math-adv-g9-u3-l01..l06`
    (`adv-9-functions`): область определения/значений, чётность и симметрия,
    монотонность, нули и метод интервалов, исследование по графику,
    связи представлений;
  - `unit-13/` — `math-adv-g9-u4-l01..l06` (`adv-9-probability-project`):
    правило суммы/произведения, перестановки и размещения, сочетания,
    вероятность с комбинаторикой, повторные испытания, мини-проект;
  - 108 заданий (60 классных + 48 домашних), 148 баллов; `text_input` — 24,
    `numeric_input` — 21, `single_choice`/`matching`/`ordering`/
    `multi_choice`/`manual_review` — по 12, `expression` — 3;
  - фигуры с `alt`/`desc`: `function_plot` — 3, `coordinate_points` — 2,
    `bar_chart` — 1, `histogram` — 1;
  - `textbookRefs`: «Математика технологического прорыва. Алгебра: 9-й класс»
    (ФПУ 2.1.2.4.4.3), `line: techno-breakthrough`, `level: advanced`;
  - критерии advanced: в каждом уроке 5/9 заданий с объяснением,
    блок «Почему это работает», `manual_review` в каждом ДЗ;
  - 2 юнита 9 класса; всего **817 уроков**; валидатор зелёный.
- **M16 (контент: advanced 8, functions + data, 10 уроков):**
  - `content/math/grade-08/unit-12/` — `math-adv-g8-u3-l01..l06`
    (`adv-8-functions`): квадратичная функция, сдвиги графика, вершина и ось
    симметрии, растяжение/отражение, квадратичная модель (максимум/минимум),
    связи представлений;
  - `unit-13/` — `math-adv-g8-u4-l01..l04` (`adv-8-data-project`):
    независимые события, дисперсия и стандартное отклонение, сравнение
    распределений по диаграммам/гистограммам, мини-проект;
  - 90 заданий (50 классных + 40 домашних), 123 балла; `numeric_input` — 20,
    `text_input` — 20, `single_choice` — 10, `multi_choice` — 10,
    `matching` — 9, `ordering` — 8, `manual_review` — 10, `expression` — 3;
  - фигуры с `alt`/`desc`: `function_plot` — 4, `coordinate_points` — 1,
    `bar_chart` — 1, `histogram` — 1;
  - `textbookRefs`: «Математика технологического прорыва. Алгебра: 8-й класс»
    (ФПУ 2.1.2.4.4.2), `line: techno-breakthrough`, `level: advanced`;
  - критерии advanced: в каждом уроке не менее 4/9 заданий с объяснением,
    блок «Почему это работает», `manual_review` в каждом ДЗ;
  - 2 юнита 8 класса; всего **805 уроков**; валидатор зелёный.
- **M15 (контент: advanced 7, functions + data, 10 уроков):**
  - `content/math/grade-07/unit-19/` — `math-adv-g7-u3-l01..l06`
    (`adv-7-functions`): линейная функция и график, угловой коэффициент,
    таблица → график, линейные модели (скорость/стоимость), пересечение
    графиков, связи представлений;
  - `unit-20/` — `math-adv-g7-u4-l01..l04` (`adv-7-data-project`):
    вероятность, статистические меры, диаграммы/гистограммы, мини-проект;
  - 90 заданий (50 классных + 40 домашних), 124 балла; `text_input` — 20,
    `numeric_input` — 19, `single_choice` — 11, `matching` — 10,
    `manual_review` — 10, `multi_choice` — 9, `ordering` — 8,
    `expression` — 3;
  - фигуры с `alt`/`desc`: `function_plot` — 2, `coordinate_points` — 1,
    `bar_chart` — 1, `histogram` — 1;
  - `textbookRefs`: «Математика технологического прорыва. Алгебра: 7-й класс»
    (ФПУ 2.1.2.4.4.1), `line: techno-breakthrough`, `level: advanced`;
  - критерии advanced: в каждом уроке не менее 4/9 заданий с объяснением,
    блок «Почему это работает», `manual_review` в каждом ДЗ;
  - 2 юнита 7 класса; всего **795 уроков**; валидатор зелёный.
- **M13 (контент: advanced 11 класс, Физтех/вертикаль, 30 уроков):**
  - `content/math/grade-11/unit-09/` — `math-adv-g11-u1-l01..l08`
    (`adv-11-algebra`): показательные уравнения, логарифмы и их
    свойства, логарифмические уравнения и неравенства, параметр,
    системы, итог;
  - `unit-10/` — `math-adv-g11-u2-l01..l08` (`adv-11-analysis`):
    первообразная, определённый интеграл, площадь, применения,
    исследование функций, наибольшее значение, показательная и
    логарифмическая функции, итог;
  - `unit-11/` — `math-adv-g11-u3-l01..l06` (`adv-11-geometry`):
    цилиндр, конус, шар и сфера, сечения, комбинированные тела, итог;
  - `unit-12/` — `math-adv-g11-u4-l01..l04` (`adv-11-probability`):
    вероятность и комбинаторика, независимость, статистика, итог;
  - `unit-13/` — `math-adv-g11-u5-l01..l04` (`adv-11-exam-project`):
    выбор темы, разбор экзаменационных задач, модель и рефлексия,
    защита проекта;
  - 270 заданий (150 классных + 120 домашних), 467 баллов;
    `single_choice` — 60, `expression` — 17, `ordering` — 30,
    `matching` — 30, `text_input` — 30, `multi_choice` — 30,
    `manual_review` — 30, `numeric_input` — 43;
    30 фигур с `alt`/`desc` (`function_plot`, `coordinate_points`,
    `polygon`, `circle`, `bar_chart`, `histogram`);
  - критерии advanced для 11 класса: 120/270 объяснений (44,4 %),
    не менее 54/270 нестандартных (20,0 %);
  - textbookRefs: алгебра/анализ — `pratusevich` (без `parts`, как в
    записи ФПУ 2.1.3.5.1.2); геометрия — `vertical` (2 части);
    вероятность/проект — `vertical` (запись 10–11 классов, 1 часть);
  - advanced-курс: **40 курсов** (29 base + 11 advanced), всего **785 уроков**;
    валидатор зелёный.
- **M12 (контент: advanced 10 класс, профиль/Физтех, 30 уроков):**
  - `content/math/grade-10/unit-09/` — `math-adv-g10-u1-l01..l08`
    (`adv-10-algebra`): тождества, квадратные уравнения, параметр,
    неравенства, системы, доказательства, оценки, итог;
  - `unit-10/` — `math-adv-g10-u2-l01..l08` (`adv-10-analysis`):
    функции, область определения, пределы, производная, касательная,
    исследование, наибольшее значение, итог;
  - `unit-11/` — `math-adv-g10-u3-l01..l06` (`adv-10-geometry`):
    аксиомы стереометрии, сечения, векторы, скалярное произведение,
    окружность и углы, итог;
  - `unit-12/` — `math-adv-g10-u4-l01..l04` (`adv-10-probability`):
    вероятность, условная вероятность, статистика, итог;
  - `unit-13/` — `math-adv-g10-u5-l01..l04` (`adv-10-project`):
    вопрос и гипотеза, сбор данных, модель и вывод, защита;
  - 270 заданий (150 классных + 120 домашних), 466 баллов;
    `single_choice` — 60, `expression` — 16, `ordering` — 30,
    `matching` — 30, `text_input` — 30, `multi_choice` — 30,
    `manual_review` — 30, `numeric_input` — 44;
    30 фигур с `alt`/`desc` (`function_plot`, `coordinate_points`,
    `polygon`, `circle`, `bar_chart`, `histogram`);
  - критерии advanced для 10 класса: 120/270 объяснений (44,4 %),
    не менее 54/270 нестандартных (20,0 %);
  - textbookRefs: алгебра/анализ — `pratusevich` (2 части);
    геометрия, вероятность и проект — `vertical` (геометрия 2 части,
    вероятность/проект 1 часть);
  - advanced-курс: **39 курсов** (29 base + 10 advanced), всего **755 уроков**;
    валидатор зелёный.

## [1.3.0] — 2026-12-07

**Тринадцатый релиз: advanced 1–9, Петерсон 1–6, 725 уроков.**

### Added
- **M11 (контент: advanced 6 класс, Дорофеев/Петерсон, 26 уроков):**
  - `content/math/grade-06/unit-05/` — `math-adv-g6-u1-l01..l06`
    (`adv-6-divisibility`): признаки делимости, НОД/НОК, остатки,
    взаимно простые числа, оценка, итог;
  - `unit-06/` — `math-adv-g6-u2-l01..l06` (`adv-6-ratios`): отношения,
    пропорции, проценты, масштаб, задачи на пропорции, итог;
  - `unit-07/` — `math-adv-g6-u3-l01..l08` (`adv-6-geometry`): углы,
    смежные и вертикальные углы, многоугольники, площади, окружность,
    длина окружности, развёртки, итог;
  - `unit-08/` — `math-adv-g6-u4-l01..l06` (`adv-6-data-project`):
    среднее, медиана и мода, таблицы и диаграммы, гистограммы,
    вероятность, мини-проект;
  - 234 задания (130 классных + 104 домашних), 393 балла;
    `single_choice` — 51, `numeric_input` — 48, `ordering` — 26,
    `matching` — 26, `text_input` — 26, `multi_choice` — 26,
    `manual_review` — 26, `expression` — 3, `fraction` — 2;
    26 фигур с `alt`/`desc` (`number_line`, `bar_chart`, `polygon`,
    `angle`, `circle`, `histogram`);
  - критерии advanced для 6 класса: 104/234 объяснений (44,4 %),
    не менее 47/234 нестандартных (20,1 %);
  - advanced-курс: **38 курсов** (29 base + 9 advanced), всего **725 уроков**;
    валидатор зелёный.
- **M10 (контент: advanced 5 класс, Дорофеев/Петерсон, 26 уроков):**
  - `content/math/grade-05/unit-05/` — `math-adv-g5-u1-l01..l08`
    (`adv-5-natural`): натуральные числа, делимость, НОД/НОК,
    оценка, текстовые модели, итог;
  - `unit-06/` — `math-adv-g5-u2-l01..l06` (`adv-5-fractions`):
    дроби, действия с дробями, проценты, отношения, задачи на части;
  - `unit-07/` — `math-adv-g5-u3-l01..l06` (`adv-5-geometry`): площади,
    объёмы, симметрия, углы, окружность и конструкции;
  - `unit-08/` — `math-adv-g5-u4-l01..l06` (`adv-5-data-project`):
    таблицы, диаграммы, среднее, мини-проект и защита;
  - 234 задания (130 классных + 104 домашних), 393 балла;
    `single_choice` — 52, `numeric_input` — 45, `ordering` — 26,
    `matching` — 26, `text_input` — 26, `multi_choice` — 26,
    `manual_review` — 26, `fraction` — 4, `expression` — 3;
    26 фигур с `alt`/`desc` (`number_line`, `bar_chart`, `polygon`,
    `circle`, `angle`);
  - критерии advanced для 5 класса: 104/234 объяснений (44,4 %),
    не менее 47/234 нестандартных (20,1 %);
  - advanced-курс: **37 курсов** (29 base + 8 advanced), всего **699 уроков**;
    валидатор зелёный.
### Fixed
### Changed
- **Sprint S-23d (ускорение полного pytest, KI-029; BackEnd/Infra):**
  - `catalog_session` импортирует 673 урока один раз за сессию; функция
    `catalog` больше не импортирует и не удаляет контент;
  - autouse `reset_catalog` перед тестами с БД возвращает `published` и
    удаляет временные курсы/юниты/уроки; `draft`/`review` переключаются
    дешёвым `set_catalog_status` (`UPDATE`);
  - `test_import_lessons` проверяет session-импорт и upsert одного урока,
    без двух полных импортов; Argon2 в тестах — time_cost=1/memory=8 MiB;
  - полный прогон: **34:23 → 1:52** (257 passed, coverage 94,33 %);
  - CONTRIBUTING § 5.1 (runbook), KI-029 Fixed, отчёт
    `docs/sprint-reports/S-23d-2026-12-07.md`.


## [1.2.0] — 2026-12-07

**Двенадцатый релиз: Петерсон 1–4 (advanced), изолированный CI, KI-029.**

### Added
- **M9 (контент: Петерсон 4 класс, углублённо, 24 урока):**
  - `content/math/grade-04/unit-05/` — `math-adv-g4-u1-l01..l06`
    (`adv-4-numbers`): доли и дроби, сравнение, координатный луч,
    смешанные числа, оценка, итог;
  - `unit-06/` — `math-adv-g4-u2-l01..l06` (`adv-4-fractions`):
    сложение и вычитание дробей, смешанные числа, задачи, модели, итог;
  - `unit-07/` — `math-adv-g4-u3-l01..l06` (`adv-4-geometry`): углы,
    площади составных фигур, объём, развёртки, периметр и площадь, итог;
  - `unit-08/` — `math-adv-g4-u4-l01..l06` (`adv-4-data`): среднее,
    таблицы, диаграммы, гистограммы, мини-проект, итог;
  - 216 заданий (120 классных + 96 домашних), 362 балла; `single_choice` — 48,
    `fraction` — 20, `numeric_input` — 26, `ordering` — 24,
    `matching` — 24, `text_input` — 24, `multi_choice` — 24,
    `manual_review` — 24, `expression` — 2;
    24 фигуры с `alt`/`desc` (`number_line`, `bar_chart`, `polygon`,
    `angle`, `histogram`);
  - критерии advanced для 4 класса: 96/216 объяснений (44,4 %),
    не менее 45/216 нестандартных (20,8 %);
  - advanced-курс: **36 курсов** (29 base + 7 advanced), всего **673 урока**;
    валидатор зелёный.
- **M8 (контент: Петерсон 3 класс, углублённо, 24 урока):**
  - `content/math/grade-03/unit-05/` — `math-adv-g3-u1-l01..l06`
    (`adv-3-numbers`): многозначные числа, сравнение, округление,
    прикидка, нули в записи, итог;
  - `unit-06/` — `math-adv-g3-u2-l01..l08` (`adv-3-multiplication`):
    табличное и внетабличное умножение, распределительный закон,
    умножение на 10/100, деление, задачи, проверка, итог;
  - `unit-07/` — `math-adv-g3-u3-l01..l05` (`adv-3-geometry`): площадь,
    периметр, разрезания, симметрия, итог;
  - `unit-08/` — `math-adv-g3-u4-l01..l05` (`adv-3-data`): сбор данных,
    таблицы, диаграммы, выводы, итог;
  - 216 заданий (120 классных + 96 домашних), 360 баллов; `single_choice` — 49,
    `numeric_input` — 48, `ordering` — 24, `matching` — 24,
    `multi_choice` — 24, `text_input` — 23, `manual_review` — 24;
    24 фигуры с `alt`/`desc`;
  - критерии advanced для 3 класса: 95/216 объяснений (44,0 %),
    не менее 35/216 нестандартных (16,2 %);
  - advanced-курс: **35 курсов** (29 base + 6 advanced), всего **649 уроков**;
    валидатор зелёный.
- **M7 (контент: Петерсон 2 класс, углублённо, 24 урока):**
  - `content/math/grade-02/unit-05/` — `math-adv-g2-u1-l01..l06`
    (`adv-2-numbers`): разряды, сравнение, модели, оценка, чётность, итог;
  - `unit-06/` — `math-adv-g2-u2-l01..l08` (`adv-2-operations`):
    умножение/деление, таблица, обратные задачи, текстовые задачи,
    проверка, действия с 10;
  - `unit-07/` — `math-adv-g2-u3-l01..l05` (`adv-2-geometry`): периметр,
    площадь на клетках, симметрия, конструирование, итог;
  - `unit-08/` — `math-adv-g2-u4-l01..l05` (`adv-2-logic-data`): таблицы,
    закономерности, мини-исследование, выводы, итог;
  - 216 заданий (120 классных + 96 домашних), 360 баллов; `text_input` — 24,
    `single_choice` — 48, `numeric_input` — 48, `ordering` — 24,
    `matching` — 24, `multi_choice` — 24, `manual_review` — 24;
    24 фигуры с `alt`/`desc`;
  - критерии advanced для 2 класса: 96/216 объяснений (44,4 %),
    35/216 нестандартных (16,2 %);
  - advanced-курс: **34 курса** (29 base + 5 advanced), всего **625 уроков**;
    валидатор зелёный.
- **M6 (контент: Петерсон 1 класс, углублённо, 24 урока):**
  - `content/math/grade-01/unit-05/` — `math-adv-g1-u1-l01..l08`
    (`adv-1-numbers`): числа, сравнение, модели, соседи, чётность,
    логические таблицы, итог;
  - `unit-06/` — `math-adv-g1-u2-l01..l08` (`adv-1-arithmetic`):
    сложение/вычитание, связь действий, обратные задачи, схемы,
    ловушки, счёт до 20;
  - `unit-07/` — `math-adv-g1-u3-l01..l04` (`adv-1-geometry`): формы,
    симметрия, конструирование, пространство;
  - `unit-08/` — `math-adv-g1-u4-l01..l04` (`adv-1-logic-data`):
    закономерности, таблицы, простые выводы, итог;
  - 216 заданий (120 классных + 96 домашних), 360 баллов; `text_input` — 24,
    `single_choice` — 48, `numeric_input` — 48, `ordering` — 24,
    `matching` — 24, `multi_choice` — 24, `manual_review` — 24;
    25 фигур с `alt`/`desc`;
  - критерии advanced для 1 класса: 96/216 объяснений (44,4 %),
    33/216 нестандартных (15,3 %);
  - advanced-курс: **33 курса** (29 base + 4 advanced), всего **601 урок**;
    валидатор зелёный.
- (пустая секция — изменения следующего релиза)

## [1.1.0] — 2026-12-07

**Одиннадцатый релиз: advanced 8–9, self-hosted шрифты, роль auditor.**

### Added
- **M5 (контент: углублённая математика 9 класса, 16 уроков):**
  - `content/math/grade-09/unit-10/` — `math-adv-g9-u1-l01..l08`
    (`adv-9-algebra`): арифметическая и геометрическая прогрессии,
    уравнения и системы, неравенства, параметр, доказательства,
    текстовые задачи, итоговая связка;
  - `content/math/grade-09/unit-11/` — `math-adv-g9-u2-l01..l08`
    (`adv-9-geometry`): векторы, скалярное произведение, координатный
    метод, окружность, вписанные углы, площади/подобие, доказательства,
    итоговая связка;
  - 144 задания (80 классных + 64 домашних), 240 баллов; `text_input` — 33,
    `numeric_input` — 29, `single_choice` — 16, `ordering` — 16,
    `multi_choice` — 16, `manual_review` — 16, `matching` — 14,
    `expression` — 4; 10 фигур с `alt`/`desc`;
  - критерии advanced: 79/144 заданий с объяснением (54,9 %),
    не менее 32/144 нестандартных (22,2 %);
  - advanced-курс: **32 курса** (29 base + 3 advanced), всего **577 уроков**;
    валидатор зелёный.

### Fixed
- **S-23c (детерминированный локальный CI и диагностика; BackEnd/Infra):**
  - `scripts/ci.ps1` запускает pytest против отдельной БД **`ruschool_test`**
    (`DROP`/`CREATE` + `alembic upgrade head`) и Redis DB `15`; dev-БД
    `ruschool` не читается и не изменяется, seeds в тестовую БД не нужны;
  - причина флаки на 543+ уроках: dev-БД накапливала `courses`/`units` от
    прерванных/частичных прогонов (очистка тестов удаляет не всё), из-за чего
    `test_courses`/`test_level_courses` видели лишние курсы; на GitHub БД всегда
    свежая;
  - preflight: отказ при незавершённых `ruschool-*-run-*` (+ `-CleanupStale`);
  `finally` удаляет контейнеры прогона, дропает тестовую БД и снимает lock —
    в том числе при ошибке/Ctrl+C; параллельный `ci.ps1` блокируется lock-файлом;
  - диагностика: `artifacts/ci-<timestamp>/` (`ci.log`, `pytest.log` с
    `--tb=short --durations=15`, `docker-infra.log`, `docker-ps.txt`), краткий
    вывод упавшего шага/тестов; явные таймауты pytest/docker-шагов;
  - `docs/CONTRIBUTING.md` — как запускать контур, разбирать падения и почему
    dev-БД не трогается; отчёт `docs/sprint-reports/S-23c-2026-12-07.md`,
    TASK-S-23c ✅; заведён KI-029 (время полного прогона ~30 мин, кэш импорта
    контента — отдельная задача).
- **S-23a (self-hosted шрифты, KI-028 → Fixed; Frontend):**
  - `frontend/public/brand/fonts/` — 14 woff2-сабсетов Inter (400/600/700),
    Montserrat (600/700) и Manrope (500/600) для Latin + Cyrillic, собраны
    из официальных variable-шрифтов Google Fonts (OFL); лицензии
    `OFL.txt` + `OFL-Inter/Montserrat/Manrope.txt`;
  - `@font-face` с `font-display: swap`, `unicode-range` и локальными
    путями `/brand/fonts/*.woff2`; `--font-base`/`--font-heading` и
    fallback-стек сохранены;
  - `index.html` — preload Inter 400 Cyrillic и Montserrat 700 Cyrillic
    с `crossorigin`; внешних `fonts.googleapis.com`/`fonts.gstatic.com`
    нет;
  - Vitest проверяет @font-face/пути/OFL/preload; e2e — отсутствие внешних
    font-запросов и `document.fonts.check` для Inter/Montserrat/Manrope;
  - KI-028 переведён в Fixed; отчёт
    `docs/sprint-reports/S-23a-2026-12-07.md`, TASK-S-23a ✅.

### Added
- **M4 (контент: углублённая математика 8 класса, 18 уроков):**
  - `content/math/grade-08/unit-10/` — `math-adv-g8-u1-l01..l10`
    (`adv-8-algebra`): квадратные уравнения, Виета, разложение,
    интервалы, системы, параметр, текстовые задачи, равносильность,
    замены, итоговая связка;
  - `content/math/grade-08/unit-11/` — `math-adv-g8-u2-l01..l08`
    (`adv-8-geometry`): подобие, Пифагор, площади, хорды, касательные,
    вписанные углы, координаты, разбор доказательств;
  - 162 задания (90 классных + 72 домашних), 280 баллов; `expression` — 10,
    `manual_review` — 18, `text_input` — 33, `numeric_input` — 28,
    `single_choice` — 19, `ordering` — 18, `matching` — 18,
    `multi_choice` — 18; 15 фигур с `alt`/`desc`;
  - критерии advanced: 87/162 заданий с объяснением (53,7 %),
    не менее 36/162 нестандартных (22,2 %);
  - advanced-курс: **31 курс** (29 base + 2 advanced), всего **561 урок**;
    валидатор зелёный.
- **Sprint S-23b (роль `auditor`, read-only аудит; BackEnd):**
  - `USER_ROLES`/`ck_users_role` += `auditor`; миграция `s23_auditor_role`
    (существующие роли не меняются); identity staff: email обязателен,
    login NULL;
  - auditor: GET `/admin/audit`, `/admin/users`, `/admin/providers`,
    `/admin/quotas`, `/admin/classes`; любые POST/PUT/PATCH/DELETE → 403
    `forbidden`; admin — без изменений;
  - `/admin/users` для auditor — только служебные поля: email/login скрыты,
    displayName `[name]`, поиск `q` не ищет по ПДн;
  - RLS: auditor получает только SELECT `class_members` (для memberCount),
    попытки/решения/согласия недоступны;
  - JWT несёт роль, dependency `require_auditor_or_admin`; чтение auditor не
    аудируется (решение MVP, задокументировано);
  - тесты матрицы прав/JWT/миграции; SPEC §6, CHANGELOG, отчёт,
    TASK-S-23b ✅.
- (пустая секция — изменения следующего релиза)

## [1.0.0] — 2026-12-04

**v1.0: платформа готова — 3 предмета (543 урока, 30 курсов), админка, LLM-шлюз, AI-подсказки и AI-учитель, PII-маскирование.**

### Added
- **Sprint S-22c (UI уровней курсов base/advanced, ADR-015; Frontend):**
  - `/catalog` — каталог 30 курсов (29 base + 1 advanced) с фильтром
    «Все / Базовый / Углублённый», счётчиками 30/29/1 и состоянием в
    `?level=base|advanced` (сохраняется при возврате из курса);
  - бейджи уровня на карточках, в заголовке курса и в списке уроков:
    «углублённый» (info) и «базовый» (neutral), текст + токены темы;
  - `/courses/:courseId` — страница курса с уровнем, модулями, уроками и
    возвратом в каталог с сохранённым фильтром; advanced-курс
    «Математика, 7 класс (углублённый)» отделён от base-секции;
  - мок-каталог: 29 base (math/rus 1–11, литература 5–11) и advanced
    math 7, `GET /courses?level=`, детали курса с 5 advanced-уроками;
    `CourseSummary.level`/`CourseDetail.level`; контрактные тесты;
  - пункт «Каталог» в навигации и кнопка на дашборде (доступно и на
    375 px), lazy-чанки каталога/курса;
  - Vitest: бейджи, фильтры и счётчики, состояние из query, страница
    advanced/base; e2e: фильтр, бейдж, переход в advanced-курс,
    сохранение состояния, axe light/dark, 375 px;
  - CHANGELOG/отчёт `docs/sprint-reports/S-22c-2026-12-04.md`, TASK-S-22c ✅.
- **M3 (контент: углублённая геометрия 7 `adv-7-geometry`, 8 уроков):**
  - `content/math/grade-07/unit-18/` — `math-adv-g7-u2-l01..l08`,
    `level: advanced`, `line: techno-breakthrough`: признаки равенства,
    равнобедренный треугольник, параллельные прямые, сумма углов,
    построения, площади, окружность, разбор доказательств;
  - 72 задания (40 классных + 32 домашних), 138 баллов; `text_input` — 16,
    `single_choice` — 14, `numeric_input` — 9, `ordering` — 8,
    `matching` — 8, `multi_choice` — 8, `manual_review` — 8,
    `expression` — 1; 9 фигур с `alt`/`desc`;
  - критерии advanced: 40/72 заданий с объяснением (55,6 %),
    21/72 нестандартных (29,2 %);
  - рубрика `docs/METHODOLOGY-PROOF-RUBRIC.md` (5 критериев, 0–3,
    зачёт/незачёт);
  - advanced-курс: **30 курсов** (29 base + 1 advanced), всего
    **543 урока**; валидатор зелёный.
- **Sprint S-22b (PII-маскирование LLM-промптов + FinOps-точность, KI-011; BackEnd):**
  - `backend/domains/llm/pii.py`: `mask_text`/`mask_meta` — email → `[email]`,
    login → `[login]`, ФИО/displayName → `[name]`, телефон → `[phone]`,
    адрес → `[address]`, имя файла → `[file].png` (только расширение);
    математика, текст задания и ответы не заменяются;
  - `ai/hint` и `ai/review-assist` маскируют prompt/вопрос/историю до отправки
    провайдеру; review-assist передаёт только `ext` и размер (без
    `original_name`); логи/аудит — после маскирования;
  - FinOps: цены за 1K токенов prompt/completion из `LlmProvider.extra`
    (`inputCostPer1kRub`/`outputCostPer1kRub`) с fallback на env,
    `llm_usage.cost_rub` точно до 4 знаков, `/admin/quotas.costRub` — 2 знака,
    `budgetWarning` при >80 % бюджета (без блокировки);
  - тесты PII/математики/идемпотентности, `original_name`, точной стоимости,
    `budgetWarning`; KI-011 Fixed (в объёме LLM-промптов), SPEC §6/§7, отчёт.
- **M2 (контент: пилот углублённой алгебры 7 класса `proof-basics`, 5 уроков):**
  - `content/math/grade-07/unit-17/` — `math-adv-g7-u1-l01..l05`,
    `level: advanced`, `line: techno-breakthrough`: доказательство,
    равносильные преобразования, параметр, метод интервалов, синтез;
  - 45 заданий (25 классных + 20 домашних), 90 баллов; `expression` — 4,
    `manual_review` — 5, `text_input` — 10; одна фигура `number_line`;
  - критерии advanced: блок «Почему это работает» в каждом уроке,
    25/45 заданий с объяснением (55,6 %), 17/45 нестандартных (37,8 %);
  - advanced-курс: **30 курсов** (29 base + 1 advanced), всего
    **535 уроков**; валидатор зелёный.
- **Sprint S-22a (уровневые курсы base/advanced, ADR-015; BackEnd):**
  - `lesson.v1` v1.4: top-level `lesson.level` (`base|advanced`, default base),
    Pydantic `Lesson.level`; `textbookRefs[].level` сохранён;
  - миграция `s22_level_courses`: `courses.level` (default base), уникальность
    `(subject, grade, level)`, base-курсы/уроки/назначения не меняются;
  - каталог/импорт: base uuid5 без изменений, advanced — отдельные course/unit
    id, title «(углублённый)», группировка по `(subject, grade, level)`;
  - API: `CourseOut.level`, `CourseDetailOut.level`, фильтр
    `GET /courses?level=base|advanced`; advanced-курс появляется только при
    advanced-уроках; тесты уровней/стабильности base id;
  - CHANGELOG/SPEC §6, отчёт `docs/sprint-reports/S-22a-2026-12-04.md`,
    TASK-S-22a ✅.

## [0.9.0] — 2026-12-04

**Десятый релиз: AI-учитель (`/ai/review-assist`) и флаги античита в кабинете учителя.**

### Added
- **Sprint S-21b (AI-анализ работы в кабинете учителя, ADR-011; Frontend):**
  - `features/teacher/AiReviewAssist` в карточке ревью: кнопка «Помочь
    проверить»/«Повторить анализ» (teacher/admin), loading/error, повторный
    запрос с `force`, ошибки 503 `ai_unavailable`, 409
    `submission_not_ready`, 429 `rate_limited` без блокировки ручного ревью;
  - результат: экранированный `analysis`, `confidence` 0–100 %, бейджи
    `low_effort`/`plagiarism_suspected`/`ai_assistance_suspected`/
    `profile_mismatch` с расшифровкой, неизвестные флаги скрываются,
    `aria-live` и подпись «Сигнал, а не вердикт — решение за учителем»;
  - вердикт accepted/rejected и комментарий остаются ручными; блок остаётся
    доступным после ревью (для reviewed запрос идёт с `force`), результат
    сбрасывается при выборе другой работы;
  - mock `POST /ai/review-assist` (успех, 503/429 по mock-сценарию, force)
    и контрактные тесты; Vitest на анализ/флаги/уверенность/unknown/ошибки/
    роль student/manual verdict; e2e на 375 px и axe light/dark;
  - контраст secondary-кнопки в тёмной теме исправлен на токен
    `surface-container-highest`;
  - CHANGELOG/отчёт `docs/sprint-reports/S-21b-2026-12-04.md`, TASK-S-21b ✅.
- **Sprint S-21a (`POST /ai/review-assist`, ADR-011; BackEnd):**
  - `backend/domains/ai/review.py` — AI-учитель: BOLA/force (reviewed), текст
    задания/метаданные/история попыток без отправки изображения, prompt-политика
    JSON, локальные флаги low_effort/plagiarism/profile_mismatch, флаги
    провайдера только из белого списка (ai_assistance — только от провайдера);
  - пост-фильтр JSON: analysis ≤500 без HTML/script, confidence 0..1,
    неизвестные флаги отбрасываются; вердикт submission не меняется;
  - 503 `ai_unavailable` при недоступном шлюзе/таймауте, 409
    `submission_not_ready` для reviewed без force, rate-limit 20/мин teacher;
  - аудит `ai.review.assisted` (submissionId/teacherId/provider/flags/tokens)
    без текста анализа; тесты `test_ai_review_assist.py` (fake gateway);
    CHANGELOG/SPEC §6, отчёт `docs/sprint-reports/S-21a-2026-12-04.md`,
    TASK-S-21a ✅.
- (пустая секция — изменения следующего релиза)

### Documented
- **ADR-016 — песочница исполнения кода:** отдельный `sandbox-runner` (non-root,
  read-only, internal-сеть, rlimits, timeout 5 с, вывод 16 КБ), `POST /sandbox/run`
  (student, BOLA, rate-limit, аудит без кода); задача S-25.
- **География 5 (S-24a):** 20 уроков, ФПУ 1.1.2.11.1.1 (Алексеев, 5–6 классы).
- **География 5–9 (S-24a/b):** линии `alekseev`/`lobzhanidze`/`domogatskikh`,
  канонические юниты 5–9 (23 юнита); стартуют 5 и 6 классы параллельно
  (content + meta worktrees). Карты декларативно не поддерживаются — схемы ADR-012.
- **Advanced 7–9 (закрытие плана M1):** задачи M15–M17 — functions/data
  (7, 8) и functions/probability (9), по 10–12 уроков; после них advanced — 290 уроков.
- **Advanced 10–11:** канонические юниты профиля (algebra/analysis/geometry/
  probability/project) и задачи M12–M13 (по 30 уроков); M14 — сверка изданий
  и страниц ФПУ (KI-017).
- **Advanced 5–6:** канонические юниты Дорофеева/Петерсона (5: natural/fractions/
  geometry/data-project; 6: divisibility/ratios/geometry/data-project) и задачи
  M10–M11 (по 26 уроков).
- **KI-029 (ускорение тестов):** задача S-23d — кэш импорта/template-БД, цель <10 мин.
- **Advanced-трек 1–4, 8–9:** добавлены канонические юниты (Петерсон 1–4;
  технологический прорыв 8–9) и задачи M4–M9 — план 292 урока; M4/M6 стартуют.
- **Долги:** S-23a (self-hosted шрифты, KI-028), S-23b (роль auditor),
  S-23c (диагностика локального ci.ps1 после флаки на 543).
- **M1 — концепция и план углублённых курсов (ADR-015):**
  `docs/METHODOLOGY-ADVANCED.md` — критерии «advanced, а не base+»,
  линии ФПУ 2026/27 (Петерсон 1–4; Дорофеев/Петерсон 5–6;
  «Математика технологического прорыва» 7–9; профиль 10–11,
  «Математическая вертикаль», «Математика для знатоков»),
  план 1–11 на 292 урока, пилот `adv-7-proof`, риски и дорожная карта;
  отчёт `docs/sprint-reports/M1-2026-12-04.md`, TASK-M1 ✅.

## [0.8.0] — 2026-12-04

**Девятый релиз: LLM-шлюз и AI-подсказки (`/ai/hint`).**

### Added
- **Sprint S-20b (`POST /ai/hint`, ADR-011; BackEnd):**
  - `backend/domains/ai/` — сократическая подсказка владельцу in_progress-попытки:
    BOLA/consent/статус, system-политика (без готового ответа/решения, ≤2
    предложений/300 символов), task=hint/maxTokens≤200;
  - пост-фильтр engine `correctAnswer`/`solutionSteps` (text_norm + numeric) →
    безопасный шаблон, лог `ai.hint.blocked` без текста; hintsUsed +1 (cap 3);
  - 503 `ai_unavailable` при недоступном шлюзе/квоте, rate-limit 10/мин student
    и 20/мин attempt, аудит `ai.hint.issued` без текстов;
  - тесты `test_ai_hint.py` (fake gateway, утечка эталона, BOLA/consent/status,
    cap hintsUsed, rate-limit, caplog); CHANGELOG/SPEC §6, отчёт
    `docs/sprint-reports/S-20b-2026-12-04.md`, TASK-S-20b ✅.

- **Sprint S-20a (ядро LLM-шлюза, ADR-010; BackEnd):**
  - `backend/domains/llm/` — DTO/ошибки, HTTP-адаптеры без SDK:
    `openai_compat`, `yandexgpt` (`extra.folder_id`), `gigachat`
    (OAuth + кэш токена); ретраи только timeout/5xx, таймауты из settings;
  - `LLMGateway` — порядок по priority/task (hint → локальные, review → сильные),
    fallback, circuit breaker в Redis, месячные квоты (`llm_usage` vs
    `monthly_*`/env) с hard-stop, запись usage (токены/стоимость/вызовы);
  - `llm_providers.extra` JSONB (миграция `s20_llm_extra`) для folder_id/scope;
  - ключи расшифровываются только на вызов, не логируются; тесты на
    `httpx.MockTransport` (успех/5xx/timeout/401), fallback/circuit/квоты/usage;
  - CHANGELOG/SPEC §6, отчёт `docs/sprint-reports/S-20a-2026-12-04.md`,
    TASK-S-20a ✅.
- **Sprint S-19a (админ-API и LLM-провайдеры, ADR-014; BackEnd):**
  - миграция `s19_llm_admin`: `llm_providers` (kind/name/base_url/model/
    api_key_enc/enabled/priority/лимиты) и `llm_usage` (дневные токены/стоимость/
    вызовы);
  - `app/crypto.py` — Fernet-шифрование ключей (`LLM_KEK`, в prod обязателен),
    маска `sk-***last4`, эфемерный dev-ключ с предупреждением;
  - `domains/admin`: `GET/PATCH /admin/users`, `GET /admin/classes`,
    `GET/POST/PUT/DELETE /admin/providers`, `GET/PUT /admin/quotas`,
    `GET /admin/audit`; RBAC admin, rate-limit `/admin/*`, self-protection;
  - аудит `admin.user.updated`, `admin.provider.created/updated/key_rotated`,
    `admin.quota.updated` без секретов/ПДн; тесты S-19a; контент 530/530;
  - отчёт `docs/sprint-reports/S-19a-2026-12-03.md`, TASK-S-19a ✅.
- (пустая секция — изменения следующего релиза)

## [0.7.0] — 2026-12-04

**Восьмой релиз: админка (API + UI) — провайдеры LLM, ключи, квоты, аудит.**

### Added
- **Sprint S-19b (UI-админка, ADR-014; Frontend):**
  - `features/admin/` — маршрут `/admin` только для роли admin, пункт
    навигации только у admin; учитель/ученик не видят пункт и
    перенаправляются с маршрута;
  - пять табов «Пользователи/Классы/Провайдеры LLM/Квоты/Аудит» с
    `role="tablist"`, `aria-selected`, roving tabindex и ←/→/Home/End;
  - пользователи: поиск q, фильтр по роли, смена роли и isActive с
    подтверждением, self-protection (disabled + подсказка), ошибки 403;
  - классы: агрегаты без ПДн (название/класс/ownerTeacherId/участники);
  - провайдеры LLM: маска `sk-***last4`, форма kind/name/baseUrl/model/
    apiKey (write-only, пустой ключ не меняет прежний), enabled/priority/
    лимиты, JSON-редактор extra, soft delete с подтверждением;
  - квоты: токены/стоимость/вызовы, лимиты и остатки, прогресс-бары
    shared `ProgressBar`, предупреждение >80 %, период, PUT лимитов;
  - аудит: точные action, фильтр actorId, пагинация, meta без секретов;
  - мок-слой admin: пользователи/классы/провайдеры/квоты/аудит, PATCH,
    POST/PUT/DELETE, PUT quota, admin-логин и seed-данные;
  - Vitest: табы, поиск/фильтры, маска и отсутствие плейнтекста,
    self-disable, подтверждения, квоты/бары, безопасный meta, ошибки;
    e2e: admin flow, 360–420 px, axe light/dark, редирект не-админа.
## [0.6.0] — 2026-12-03

**Седьмой релиз: литература 5–11 (третий предмет) и прогресс ученика.**

### Added
- **Sprint S-18 (контент: литература 5–11, 35 уроков):**
  - `content/literature/grade-05/` … `grade-11/` — по 5 уроков:
    фольклор, литературная сказка, мифы и герои, былины, проза,
    лирика, классицизм и романтизм, золотой век, русская классика
    XIX века, Серебряный век;
  - 315 заданий (175 классных + 140 домашних), 560 баллов; `text_input` — 70
    (термины, авторы, жанры, средства выразительности),
    `single_choice` — 70, `multi_choice` — 70, `ordering` — 35,
    `matching` — 35, `manual_review` — 35;
  - только собственные пересказы и краткие общеизвестные цитаты
    (KI-002); в каждом ДЗ ровно один `manual_review`;
  - итог: **35 уроков**, всего в content/ — **530 уроков**; валидатор
    `domains.content.validate` — зелёный, `doc_lint` — 4/0.
- (пустая секция — изменения следующего релиза)

- **Sprint S-17f (UI-долг прогресса: литература и порог освоения):**
  - `/progress` — фильтр «Литература» (`lit-`) рядом с «Все/Математика/
    Русский»; чипы переносятся на 360 px без горизонтального скролла;
  - единая константа `MASTERY_MASTERED_THRESHOLD` (0.8) в
    `progressUtils.ts` для статусов, сводки и бейджей; подпись
    «Освоено (mastery ≥ 80 %)» в tooltip/aria-label и подсказка в сводке;
  - «Продолжить» на дашборде работает для любого slug, включая `lit-`
    (без предположения math-/rus-);
  - мок-прогресс дополнен литературой; тесты фильтра lit-, константы и
    lit-«продолжить», e2e фильтра «Литература» и 360 px.
- **Sprint S-17s (прогресс ученика и мобильная навигация):**
  - `features/progress/` — экран `/progress`: сводка (средний mastery,
    в процессе, освоено ≥0.8, последняя активность), фильтры
    все/математика/русский по slug `math-`/`rus-`, сортировка по недавней
    активности, mastery-бары, статусы, пустое «Пройди первый урок»,
    мобильные карточки;
  - `DashboardPage` ученика на реальных `getMyProgress`/`listMyAssignments`:
    «Продолжить» — последний урок или ближайшее назначение, 3 ближайших
    задания, средний mastery; роли teacher/parent/admin сохранены;
  - `features/navigation/BottomNav` — мобильная нижняя навигация ученика
    (Главная/Задания/Прогресс) с `aria-current`, 44px целями и safe-area,
    скрытая на desktop; верхняя навигация на мобильном компактная;
  - `shared/ui/ProgressBar`, `StatusBadge`, `EmptyState` — токены бренда,
    dark-тема, `role="progressbar"`/aria-значения; используются в
    прогрессе и дашборде;
  - мок-фикстуры прогресса (math/rus, освоенный и в процессе) и трёх
    назначений; `content/` не изменялся;
  - Vitest: mastery→статус, фильтры, сортировка, сводка, выбор
    «продолжить», bottom-nav active, ProgressBar; e2e: dashboard →
    homework → progress на 375/360px, continue в урок, axe light/dark,
    скрытие bottom-nav на desktop.
- **Sprint S-17t (кабинет учителя 2.0: табы, обзор, назначения, ревью):**
  - `features/teacher/TeacherTabs.tsx` — доступные табы (`tablist`,
    `aria-selected`, roving tabindex, ←/→/Home/End) со счётчиками
    учеников/назначений/работ;
  - `OverviewTab` — метрики (ученики, сдали/активны, mastery, требуют
    внимания), поиск по имени, сортировка по имени/mastery/попыткам/
    активности, бейджи внимания (<50 % или нет активности >7 дней),
    таблица с caption/scope и мобильные карточки;
  - `AssignmentsTab` — таблица назначений с клиентским статусом
    активное/просрочено/завершено, фильтром по типу, сортировкой по
    сроку, раскрываемой формой создания и подсветкой новой строки;
  - `ReviewTab` — фильтр uploaded/reviewed со счётчиками, список работ,
    превью img/PDF по signedUrl, комментарий, accept/reject, автопереход
    к следующей работе, горячие клавиши A/R (не срабатывают в полях
    ввода), пустые состояния и повтор загрузки;
  - `TeacherPage` — загрузка обоих статусов очереди, отдельные ошибки
    класса/очереди, сохранение смонтированной панели при обновлении,
    счётчики табов;
  - мок `listSubmissions` учитывает `status`; фикстуры без изменений
    `content/`;
  - Vitest: утилиты сортировки/поиска/статусов/внимания, табы и
    клавиатура, обзор, назначения, очередь (автопереход и hotkeys);
    e2e обновлён под табы и проверяет axe light/dark и мобильный 375px.

## [0.5.0] — 2026-12-03

**Шестой релиз: русский язык 1–11 полностью (495 уроков, 22 курса).**

### Added
- **Sprint S-17c (контент: русский язык 10–11, 20 уроков):**
  - `content/russian/grade-10/` — 10 уроков (`lexis-stylistics` — 2,
    `morphology-spelling-10` — 3, `syntax-punctuation-10` — 3,
    `speech-10` — 2); `grade-11/` — 10 (`syntax-punctuation-11` — 3,
    `spelling-11` — 2, `stylistics-11` — 2, `speech-11` — 3);
  - 180 заданий (100 классных + 80 домашних), 320 баллов; `text_input` — 40
    (30 орфография с `lower_trim_strip_punct`, 10 пунктуация с
    `lower_trim`), `single_choice` — 40, `multi_choice` — 40,
    `ordering` — 20, `matching` — 20, `manual_review` — 20;
  - разборы без NLP: `ordering`/`matching`/`choice` с явными вариантами;
  - в каждом ДЗ ровно один `manual_review` (сочинение-рассуждение,
    изложение, итоговое сочинение, фото);
  - итог: **20 уроков**, всего в content/ — **495 уроков**; валидатор
    `domains.content.validate` — зелёный, `doc_lint` — 4/0.
- (пустая секция — изменения следующего релиза)

## [0.4.1] — 2026-12-03

**Пятый релиз: русский язык 5–9 и кабинет учителя 2.0.**

### Added
- **Sprint S-17b (контент: русский язык 5–9, 35 уроков):**
  - `content/russian/grade-05/` — 7 уроков (`syntax-5` — 2,
    `phonetics-lexis-5` — 2, `morphology-5` — 3); `grade-06/` — 7
    (`morphemics-6` — 2, `morphology-6` — 3, `syntax-6` — 2);
    `grade-07/` — 7 (`morphology-7` — 3, `syntax-7` — 2, `spelling-7` —
    2); `grade-08/` — 7 (`syntax-8` — 4, `punctuation-8` — 2,
    `spelling-8` — 1); `grade-09/` — 7 (`syntax-9` — 3,
    `punctuation-9` — 2, `spelling-9` — 1, `speech-9` — 1);
  - 315 заданий (175 классных + 140 домашних), 560 баллов; `text_input` — 70
    (44 орфография с `lower_trim_strip_punct`, 26 пунктуация с
    `lower_trim`), `single_choice` — 70, `multi_choice` — 70,
    `ordering` — 35, `matching` — 35, `manual_review` — 35;
  - разборы без NLP: `ordering`/`matching`/`choice` с явными вариантами;
  - в каждом ДЗ ровно один `manual_review` (изложение/сочинение, фото);
  - итог: **35 уроков**, всего в content/ — **475 уроков**; валидатор
    `domains.content.validate` — зелёный, `doc_lint` — 4/0.
- (пустая секция — изменения следующего релиза)

## [0.4.0] — 2026-12-03

**Четвёртый релиз: русский язык 1–4 (новый предмет) и бренд-интерфейс.**

### Added
- **Sprint S-17a-c (`text`-чекер для русского, ADR-013; BackEnd):**
  - `backend/engine/checkers/text.py` — режимы `lower_trim` (default) и
    `lower_trim_strip_punct`; NFC, схлопывание пробелов, trim, lower, ё≡е для
    `russian`; strip удаляет `.,!?;:—–«»"()` (дефис и мягкий знак значимы);
  - лимиты: ответ ≤ 300 символов, `accepted` 1–20 непустых, иначе
    `InvalidExerciseError`; пустой/нестроковый/длинный ответ → incorrect;
  - `backend/domains/content/text_norm.py` — общая нормализация для engine и
    валидатора;
  - линты валидатора: accepted без пустых/краевых/двойных пробелов,
    уникальность после нормализации с учётом предмета, поддерживаемые
    `normalize`;
  - `backend/tests/test_engine_text.py` и тесты линтов в
    `test_content_validation.py`; контент 410/410 валиден; отчёт
    `docs/sprint-reports/S-17a-c-2026-12-03.md`, TASK-S-17a-c ✅.
- **Sprint S-17a-k (контент: русский язык 1–4, 30 уроков):**
  - `content/russian/grade-01/` — 7 уроков (`sounds-letters` — 4,
    `word-sentence` — 3); `grade-02/` — 8 (`sounds-letters-2` — 3,
    `spelling-basics` — 3, `sentence-punctuation` — 2); `grade-03/` — 8
    (`word-structure`, `parts-of-speech`, `spelling-3`, `punctuation-3` —
    по 2); `grade-04/` — 7 (`word-structure-4` — 2, `parts-of-speech-4` —
    2, `spelling-4` — 1, `speech-development` — 2);
  - 270 заданий (150 классных + 120 домашних), 480 баллов; `text_input` — 60
    (50 орфография с `lower_trim_strip_punct`, 10 пунктуация с
    `lower_trim`), `single_choice` — 60, `multi_choice` — 60,
    `ordering` — 30, `matching` — 30, `manual_review` — 30;
  - в каждом ДЗ ровно один `manual_review` (изложение/сочинение по картинке
    или опорным словам, фото);
  - итог: **30 уроков**, всего в content/ — **440 уроков**; валидатор
    `domains.content.validate` — зелёный, `doc_lint` — 4/0.

- **Sprint S-17u (бренд ai-brand в UI: M3-токены, логотип, типографика):**
  - `frontend/public/brand/` — `logo-icon.svg`, `favicon.svg`,
    `favicon.ico`, `apple-touch-icon.png`; `index.html` — favicon/apple
    touch и `theme-color` для light/dark;
  - `frontend/src/styles/brand.css` — роли Material 3 светлой/тёмной темы
    (`--md-sys-color-*`) и `@media (prefers-color-scheme: dark)` /
    `[data-theme="dark"]`; мост `--color-*` → M3-роли в `index.css`;
  - шапка: `logo-icon.svg` (28×28, `alt=""`, `aria-hidden`) + wordmark
    «ai-ruschool» Inter Bold; ссылка на `/`;
  - типографика: `--font-base` (Inter + system), `--font-heading`
    (Montserrat/Manrope/Inter + system) для h1–h3, без сетевых шрифтов;
  - тёмная тема: контрастные alias-роли, правки info-алертов/чипов,
    print-CSS на белом; AA-контраст и axe в light/dark;
  - тесты: Vitest токенов/контраста/логотипа; e2e assets/favicon,
    media/`data-theme` переключение, axe dark на публичных/ученика/учителя,
    мобильная шапка;
  - self-hosted `.woff2` — KI-028 (не входит).

### Documented
- **ADR-015** — уровневые курсы base/advanced: `lesson.level` (верхний уровень,
  default base), `courses.level`, уникальность `(subject, grade, level)`,
  суффикс «(углублённый)», импорт по level; миграция с сохранением id базовых
  курсов. Методист: план углублённых курсов (M1, Петерсон/вертикаль/профиль).
- **ADR-014** — админка и управление LLM-провайдерами: роль admin, `llm_providers`
  (kind openai/ollama/lmstudio/yandexgpt/gigachat), ключи write-only + Fernet
  (`LLM_KEK`), маска `sk-***last4`, квоты/FinOps, аудит `admin.*`, self-protection
  администратора; AI-эндпоинты — S-20/S-21. План [AI-CONTOUR-PLAN](docs/development/AI-CONTOUR-PLAN.md).
- **ADR-013** — предметные чекеры русского языка: `text` (`accepted`, `normalize` = `lower_trim`/`lower_trim_strip_punct`, ё≡е, лимиты, без regex/NLP), пунктуация без strip, разборы — `ordering`/`matching`, открытые — `manual_review`; **KI-027** (NLP отложен); план [S-17-PLAN](docs/development/S-17-PLAN.md).

## [0.3.1] — 2026-12-03

**Патч: figure `polygon`/`circle`, юнит «Окружность» 8 класс (KI-024/025 Fixed), 410 уроков.**

### Added
- **Sprint S-16i-u (figure `polygon` и `circle` в FigureBlock):**
  - `frontend/src/shared/api/lessonTypes.ts` — `FigureKind` +=
    `polygon`/`circle`, поля `closed`, `center`, `radius`, `arc`;
  - `FigureBlock.tsx` — polygon: замкнутый/открытый контур по `vertices`,
    подписи `labels`, marks S-16d (`right_angle`, `equal`, `parallel`),
    авто-подгонка под canvas с padding 1; circle: центр, радиус,
    пунктирная радиус-линия, точки с подписями, дуга
    `startDeg→endDeg` (0° вправо, против часовой), подпись центра;
  - SVG `<title>/<desc>` из `alt`/`desc`, декоративные маркеры
    `aria-hidden`, print-CSS; остальные 8 kinds не изменены;
  - мок-фикстура: четырёхугольник с `right_angle:A`/`equal:1:AB,CD` и
    окружность с точками/дугой; `content/` не изменялся;
  - Vitest: polygon (замкнутый/открытый, marks, viewBox), circle
    (окружность/центр/радиус/точки/дуга), fallback битых данных,
    snapshots; e2e проверяет polygon/circle в DOM и axe.
- **Sprint S-16i-k (контент: 8 класс — юнит «Окружность» + перевод
  геометрии 8–11 на `polygon`/`circle`):**
  - `content/math/grade-08/unit-09/` — 5 уроков `math-g8-u9-l01..l05`
    (`circle`): элементы окружности, центральные и вписанные углы,
    касательная, хорды и расстояние от центра, решение задач;
  - 5 circle-фигур с `center`/`radius`/`points`/`arc`/`labels` и
    `alt`/`desc`; 5 классных + 4 домашних задания, ровно один
    `manual_review` в ДЗ;
  - переведено 15 старых figure-блоков: 12 `polygon` (четырёхугольники,
    прямоугольные треугольники, основания/сечения) и 3 `circle`
    (уравнение окружности/сферы); exercises не менялись;
  - итог: **5 уроков**, всего в content/ — **410 уроков**; валидатор
    `domains.content.validate` — зелёный, `doc_lint` — 4/0.
- **Sprint S-16i-b (figure `polygon`/`circle`, schema v1.3, KI-024; BackEnd):**
  - `content/schema/lesson.v1.schema.json` — аддитивно v1.3 (без смены
    `schemaVersion`): `kind` += `polygon`/`circle`, `vertices` (≥3 пар `[x,y]`),
    `center`, `radius` (>0), `arc` (`startDeg`/`endDeg`), `closed`, `labels`;
  - `backend/domains/content/models.py` — `Figure`/`FigureArc`:
    `vertices`/`center`/`radius`/`arc`/`closed`/`labels`, Literal kinds;
  - `backend/domains/content/validate.py` — линты polygon (≥3 вершин, labels,
    marks по конвенции) и circle (radius>0, arc, точки внутри/на окружности,
    tolerance 1e-6); ошибки с id урока/блока;
  - тесты schema/pydantic/линтов; старые фигуры и 405 уроков валидны;
  - KI-024 Fixed (BackEnd, частично: SVG-рендер — S-16i-u), отчёт
    `docs/sprint-reports/S-16i-b-2026-12-03.md`, TASK-S-16i-b ✅.

## [0.3.0] — 2026-12-03

**Математика 1–11 классов полностью: 405 уроков, 11 курсов.**

### Added
- **Sprint S-16g4 (контент: математика 11 класс — алгебра и начала анализа,
  геометрия, вероятность; база, 33 урока):**
  - **Алгебра и начала анализа** (`line: alimov`, 16 уроков):
    `content/math/grade-11/unit-01/` — «Показательная и логарифмическая
    функции» (`exponential-logarithmic`, 6); `unit-02/` — «Интеграл»
    (`integral`, 5); `unit-03/` — «Уравнения и неравенства»
    (`equations-inequalities-11`, 5);
  - **Геометрия** (`line: atanasyan`, 11 уроков): `unit-04/` — «Тела
    вращения» (`solids-revolution`, 5); `unit-05/` — «Объёмы» (`volumes`, 3);
    `unit-06/` — «Координаты в пространстве» (`coordinate-space`, 3);
  - **Вероятность и статистика** (`line: vysotsky`, 6 уроков):
    `unit-07/` — «Статистика» (`statistics-11`, 3); `unit-08/` —
    «Вероятность» (`probability-11`, 3);
  - 11 figure-блоков (`function_plot` — 3, `coordinate_points` — 3,
    `triangle` — 2, `bar_chart` — 2, `histogram` — 1) с `alt`/`desc`;
    формулы KaTeX (`\log`, `\int`, `\pi`); 5 классных + 4 домашних задания,
    ровно один `manual_review` в ДЗ;
  - Итог S-16g4: **33 урока**, всего в content/ — **405 уроков**; валидатор
    `domains.content.validate` — зелёный.
- **Sprint S-16g3 (контент: математика 10 класс — алгебра и начала анализа,
  геометрия, вероятность; база, 33 урока):**
  - **Алгебра и начала анализа** (`line: alimov`, 16 уроков):
    `content/math/grade-10/unit-01/` — «Тригонометрия» (`trigonometry`, 6);
    `unit-02/` — «Производная» (`derivative`, 5); `unit-03/` — «Функции
    и графики» (`functions-10`, 5);
  - **Геометрия** (`line: atanasyan`, 11 уроков): `unit-04/` —
    «Параллельность и перпендикулярность» (`parallel-perpendicular`, 4);
    `unit-05/` — «Многогранники» (`polyhedra`, 4); `unit-06/` — «Векторы
    в пространстве» (`vectors-space`, 3);
  - **Вероятность и статистика** (`line: vysotsky`, 6 уроков):
    `unit-07/` — «Статистика» (`statistics-10`, 3); `unit-08/` —
    «Вероятность» (`probability-10`, 3);
  - 14 figure-блоков (`function_plot` — 6, `bar_chart` — 2, `triangle` — 2,
    `parallel_lines` — 1, `angle` — 1, `coordinate_points` — 1,
    `histogram` — 1) с `alt`/`desc`; формулы KaTeX, тригонометрия в градусах
    и радианах; 5 классных + 4 домашних задания, ровно один
    `manual_review` в ДЗ;
  - Итог S-16g3: **33 урока**, всего в content/ — **372 урока**; валидатор
    `domains.content.validate` — зелёный, линт matching без baseline.
- **Sprint S-16g2 (контент: математика 9 класс — алгебра, геометрия,
  вероятность; база, 33 урока):**
  - **Алгебра** (`line: makarychev`, 16 уроков):
    `content/math/grade-09/unit-01/` — «Квадратичная функция»
    (`quadratic-function`, 5); `unit-02/` — «Уравнения и неравенства»
    (`equations-inequalities`, 5); `unit-03/` — «Системы уравнений»
    (`systems-equations`, 3); `unit-04/` — «Прогрессии» (`progressions`, 3);
  - **Геометрия** (`line: atanasyan`, 11 уроков): `unit-05/` — «Векторы»
    (`vectors`, 4); `unit-06/` — «Метод координат» (`coordinate-method`, 3);
    `unit-07/` — «Теоремы синусов и косинусов» (`sine-cosine-rules`, 4);
  - **Вероятность и статистика** (`line: vysotsky`, 6 уроков):
    `unit-08/` — «Статистика» (`statistics-9`, 3); `unit-09/` —
    «Вероятность» (`probability-9`, 3);
  - 13 figure-блоков (`function_plot` — 4, `coordinate_points` — 4,
    `triangle` — 2, `bar_chart` — 2, `histogram` — 1) с `alt`/`desc`;
    формулы KaTeX, тригонометрия в градусах; 5 классных + 4 домашних
    задания, ровно один `manual_review` в ДЗ;
  - Итог S-16g2: **33 урока**, всего в content/ — **339 уроков**; валидатор
    `domains.content.validate` — зелёный.
  - **Алгебра** (`line: makarychev`, 16 уроков):
    `content/math/grade-08/unit-01/` — «Рациональные дроби»
    (`rational-fractions`, 6 уроков); `unit-02/` — «Квадратные корни»
    (`square-roots`, 5); `unit-03/` — «Квадратные уравнения»
    (`quadratic-equations`, 5);
  - **Геометрия** (`line: atanasyan`, 10 уроков): `unit-04/` —
    «Четырёхугольники» (`quadrilaterals`, 4); `unit-05/` — «Площади»
    (`areas`, 3); `unit-06/` — «Подобные треугольники»
    (`similar-triangles`, 3);
  - **Вероятность и статистика** (`line: vysotsky`, 6 уроков):
    `unit-07/` — «Статистика» (`statistics-8`, 3); `unit-08/` —
    «Вероятность» (`probability-8`, 3);
  - 12 figure-блоков (`function_plot` — 3, `triangle` — 6,
    `bar_chart` — 2, `histogram` — 1) с `alt`/`desc`; формулы KaTeX
    (`\sqrt`, `\frac`, квадратные уравнения); 5 классных + 4 домашних
    задания, ровно один `manual_review` в ДЗ;
  - Итог S-16g1: **32 урока**, всего в content/ — **306 уроков**; валидатор
    `domains.content.validate` — зелёный.
- **Sprint S-16h (линт `matching`, KI-023; BackEnd):**
  - `backend/domains/content/validate.py` — линт matching: минимум 2 пары,
    непустые `left`/`right`, уникальность левых и правых значений; ошибка
    содержит id урока и задания;
  - тесты `test_content_validation.py` (дубликат справа/слева, пустая пара,
    <2 пар, валидный случай);
  - **baseline:** включение линта выявило 16 legacy-заданий (17 дубликатов
    `pairs[].right`) в grade 2/3/7 — пары внесены в
    `MATCHING_RIGHT_DUPLICATE_BASELINE` и tracked в KI-026; новые дубликаты
    ловятся, контент 306/306 валиден.

### Fixed
- **S-16j (контент: уникальные правые значения в 16 legacy `matching`, KI-026):**
  исправлены 16 заданий в grade 2/3/7: значения `pairs[].right` сделаны
  уникальными и однозначными, `check.correctPairs` синхронизированы;
  в одном задании (`math-g7-u11-l03/ex-04`) many-to-one заменён на
  `single_choice`. Baseline больше не нужен: проверка с пустым baseline
  даёт 0 ошибок.

## [0.2.2] — 2026-12-02

**Третий релиз: математика 1–7 классов — 2–6 классы (Моро/Виленкин), 274 урока.**

### Added
- **Sprint S-16f (контент: математика 6 класс, базовая линия Виленкина — 31 урок):**
  - `content/math/grade-06/unit-01/` — юнит «Делимость чисел» (`divisibility`),
    7 уроков (`math-g6-u1-l01`…`l07`): делители и кратные, признаки делимости
    на 2/3/5/9/10, простые и составные числа, разложение на множители,
    НОД и НОК;
  - `content/math/grade-06/unit-02/` — юнит «Дроби» (`fractions-6`), 8 уроков
    (`math-g6-u2-l01`…`l08`): основное свойство дроби, сокращение, общий
    знаменатель, сравнение, сложение/вычитание с разными знаменателями,
    смешанные числа;
  - `content/math/grade-06/unit-03/` — юнит «Умножение и деление дробей»
    (`fraction-operations`), 8 уроков (`math-g6-u3-l01`…`l08`): умножение
    дробей, дробь от числа, взаимно обратные числа, деление, число по его
    дроби, дробные выражения;
  - `content/math/grade-06/unit-04/` — юнит «Отношения и пропорции»
    (`ratios-proportions`), 8 уроков (`math-g6-u4-l01`…`l08`): отношения,
    пропорции, прямая/обратная пропорциональность, масштаб, проценты;
  - 9 figure-блоков (`number_line` — 5, `bar_chart` — 2,
    `coordinate_points` — 1, `triangle` — 1) с `alt`/`desc`; формулы KaTeX,
    54 задания с `fraction`-проверкой; 5 классных + 4 домашних задания,
    ровно один `manual_review` в ДЗ; `line: vilenkin`, `level: base`;
  - Итог S-16f: **31 урок**, всего в content/ — **274 урока**; валидатор
    `domains.content.validate` — зелёный.
- **Sprint S-16e (контент: математика 5 класс, базовая линия Виленкина — 31 урок):**
  - `content/math/grade-05/unit-01/` — юнит «Натуральные числа и шкалы»
    (`natural-numbers`), 7 уроков (`math-g5-u1-l01`…`l07`): натуральные числа,
    отрезок/прямая/луч, шкалы и координатный луч, сравнение, задачи;
  - `content/math/grade-05/unit-02/` — юнит «Сложение и вычитание
    натуральных чисел» (`addition-subtraction-natural`), 8 уроков
    (`math-g5-u2-l01`…`l08`): свойства сложения/вычитания, числовые и
    буквенные выражения, уравнения, задачи;
  - `content/math/grade-05/unit-03/` — юнит «Умножение и деление натуральных
    чисел» (`multiplication-division-natural`), 8 уроков
    (`math-g5-u3-l01`…`l08`): свойства умножения/деления, деление с остатком,
    степень числа, площадь и объём, задачи;
  - `content/math/grade-05/unit-04/` — юнит «Обыкновенные дроби» (`fractions`),
    8 уроков (`math-g5-u4-l01`…`l08`): доли, обыкновенные дроби, сравнение,
    правильные/неправильные дроби, сложение и вычитание с одинаковыми
    знаменателями, задачи;
  - 9 figure-блоков (`number_line` — 4, `bar_chart` — 3,
    `coordinate_points` — 1, `triangle` — 1) с `alt`/`desc`; формулы KaTeX
    (`\frac`), 22 задания с `fraction`-проверкой; 5 классных + 4 домашних
    задания, ровно один `manual_review` в ДЗ; `line: vilenkin`, `level: base`;
  - Итог S-16e: **31 урок**, всего в content/ — **243 урока**; валидатор
    `domains.content.validate` — зелёный.
- **Sprint S-16c (контент: математика 4 класс, базовая линия Моро — 31 урок):**
  - `content/math/grade-04/unit-01/` — юнит «Числа от 1 до 1000. Повторение»
    (`numbers-1000-review`), 6 уроков (`math-g4-u1-l01`…`l06`): нумерация,
    сложение/вычитание, умножение/деление, порядок действий, задачи;
  - `content/math/grade-04/unit-02/` — юнит «Умножение и деление на
    однозначное число» (`multiply-divide-single-digit`), 8 уроков
    (`math-g4-u2-l01`…`l08`): приёмы умножения/деления, остаток, проверка,
    задачи и движение;
  - `content/math/grade-04/unit-03/` — юнит «Числа, которые больше 1000»
    (`numbers-above-1000`), 9 уроков (`math-g4-u3-l01`…`l09`): классы и
    разряды, чтение/запись, сравнение, сложение/вычитание,
    умножение/деление, задачи;
  - `content/math/grade-04/unit-04/` — юнит «Величины и геометрия»
    (`quantities-geometry-4`), 8 уроков (`math-g4-u4-l01`…`l08`): длина,
    масса, время, площадь и периметр, задачи с величинами;
  - 10 figure-блоков (`number_line` — 4, `bar_chart` — 2, `triangle` — 2,
    `angle` — 2) с `alt`/`desc`; формулы KaTeX; 5 классных +
    4 домашних задания, ровно один `manual_review` в ДЗ; `line: moro`,
    `level: base`;
  - Итог S-16c: **31 урок**, всего в content/ — **212 уроков**; валидатор
    `domains.content.validate` — зелёный.
- **Sprint S-16b (контент: математика 3 класс, базовая линия Моро — 31 урок):**
  - `content/math/grade-03/unit-01/` — юнит «Числа от 1 до 100. Повторение»
    (`numbers-100-review`), 6 уроков (`math-g3-u1-l01`…`l06`): сложение и
    вычитание в пределах 100, устные приёмы, выражения, таблицы 2–3, задачи;
  - `content/math/grade-03/unit-02/` — юнит «Табличное умножение и деление»
    (`table-multiplication`), 9 уроков (`math-g3-u2-l01`…`l09`): таблицы
    4–9, деление, связь действий, площадь и периметр прямоугольника;
  - `content/math/grade-03/unit-03/` — юнит «Внетабличное умножение и
    деление» (`off-table-multiplication`), 7 уроков (`math-g3-u3-l01`…`l07`):
    приёмы $24 \cdot 3$, $60 : 3$, деление с остатком, проверка, задачи;
  - `content/math/grade-03/unit-04/` — юнит «Числа от 1 до 1000»
    (`numbers-to-1000`), 9 уроков (`math-g3-u4-l01`…`l09`): нумерация,
    сравнение, сложение/вычитание, умножение/деление, величины, задачи;
  - 10 figure-блоков (`number_line`, `bar_chart`, `function_plot`,
    `triangle`) с `alt`/`desc`; формулы KaTeX; 5 классных + 4 домашних
    задания в каждом уроке, ровно один `manual_review` в ДЗ; `line: moro`,
    `level: base`;
  - Итог S-16b: **31 урок**, всего в content/ — **181 урок**; валидатор
    `domains.content.validate` — зелёный.
- **Sprint S-16a (контент: математика 2 класс, базовая линия Моро — 31 урок):**
  - `content/math/grade-02/unit-01/` — юнит «Числа от 1 до 100. Нумерация»
    (`numbers-to-100`), 8 уроков (`math-g2-u1-l01`…`l08`): десяток и единицы,
    счёт до 100, разрядный состав, чтение/запись, сравнение, действия на
    основе разрядов;
  - `content/math/grade-02/unit-02/` — юнит «Сложение и вычитание (устные
    приёмы)» (`addition-subtraction-100`), 8 уроков (`math-g2-u2-l01`…`l08`):
    приёмы ±, переход через десяток, выражения со скобками, задачи;
  - `content/math/grade-02/unit-03/` — юнит «Умножение и деление»
    (`multiplication-division`), 9 уроков (`math-g2-u3-l01`…`l09`): смысл
    умножения, таблицы на 2 и 3, деление, связь действий, задачи;
  - `content/math/grade-02/unit-04/` — юнит «Величины и геометрия»
    (`measurements-geometry`), 6 уроков (`math-g2-u4-l01`…`l06`): метр,
    периметр, прямоугольник и квадрат, время, задачи с величинами;
  - 10 figure-блоков (`number_line`, `bar_chart`, `triangle`, `angle`) с
    `alt`/`desc`; формулы KaTeX; 5 классных + 4 домашних задания в каждом
    уроке, ровно один `manual_review` в ДЗ; `line: moro`, `level: base`;
  - Итог S-16a: **31 урок**, всего в content/ — **150 уроков**; валидатор
    `domains.content.validate` — зелёный.

## [0.2.1] — 2026-12-02

**Патч: семантические метки фигур (KI-022).**

### Added
- **Sprint S-16d (семантические `marks` в FigureBlock, KI-022):**
  - `frontend/src/features/lesson/figureMarks.ts` — разбор конвенции:
    `right_angle[:vertex]` (triangle/angle), `equal:<n>:<segments>` (1–3
    засечки, отрезки по подписям вершин), `parallel:<segments>` (парные
    шевроны); неизвестный/невалидный формат остаётся текстом;
  - SVG-группы маркеров `aria-hidden="true"`: квадрат прямого угла,
    перпендикулярные засечки, шевроны; контрастные цвета и print-CSS,
    существующие kinds не затронуты;
  - мок-фикстура: треугольник с `right_angle:A` + `equal:1:AB,AC` и угол
    с `right_angle` для e2e (`content/` не изменялся);
  - Vitest: парсер валидных/невалидных/неизвестных marks, рендер
    right_angle/equal/parallel, текст для несуществующих вершин/отрезков,
    snapshots; e2e проверяет маркеры в DOM и axe 0 critical/serious.

## [0.2.0] — 2026-12-02

**Второй релиз: математика, 7 класс — алгебра, геометрия, вероятность и статистика.**

### Added
- **Sprint S-15b (CAS-чекер `expression` + линты валидатора; BackEnd):**
  - `backend/engine/checkers/expression.py` — sympy-чекер: безопасный парсинг
    (charset, длина ≤ 256, запрет `__`/`lambda`/`import`/`eval`/`exec`,
    `local_dict` только из `variables` и функций `sqrt/abs/sin/cos/tan/log/exp/pi/e`),
    эквивалентность `simplify` + детерминированные точки с tolerance 1e-9;
    невалидный ответ → incorrect, ошибка конфигурации → `InvalidExerciseError`;
  - dispatch `expression` в `engine/service.py`, `sympy` в зависимостях;
  - `backend/domains/content/validate.py` — линты KI-020: чётность неэкранированных
    `$` во всех текстовых полях, figure-спека (`alt`/`desc`, charset/длина `expr`,
    `domain` из 2 чисел, ≤50 точек, непустой `data` для bar_chart/histogram);
  - golden-тесты `tests/test_engine_expression.py` (раскрытие, порядок, формулы
    сокращённого умножения, мусор, инъекции, домены) и тесты линтов в
    `test_content_validation.py`; KI-005 Fixed (частично), KI-020 Fixed; отчёт
    `docs/sprint-reports/S-15b-2026-12-01.md`, TASK-S-15b закрыта (✅).
- **Sprint S-15a (контент: геометрия + вероятность и статистика, 7 класс — 37 уроков):**
  - `content/math/grade-07/unit-09/` — юнит «Начальные геометрические
    сведения» (`initial-geometry`), 5 уроков (`math-g7-u9-l01`…`l05`):
    точки/прямые/отрезки, луч и угол, измерение отрезков и углов, смежные и
    вертикальные углы; `line: atanasyan`;
  - `content/math/grade-07/unit-10/` — юнит «Треугольники» (`triangles`),
    6 уроков (`math-g7-u10-l01`…`l06`): три признака равенства,
    равнобедренный треугольник, медианы/биссектрисы/высоты, задачи;
  - `content/math/grade-07/unit-11/` — юнит «Параллельные прямые»
    (`parallel-lines`), 5 уроков (`math-g7-u11-l01`…`l05`): признаки,
    свойства, аксиома, следствия, задачи;
  - `content/math/grade-07/unit-12/` — юнит «Соотношения в треугольнике»
    (`triangle-relations`), 6 уроков (`math-g7-u12-l01`…`l06`): сумма углов,
    соотношения сторон и углов, неравенство треугольника, прямоугольные
    треугольники, катет против $30^\circ$, задачи;
  - `content/math/grade-07/unit-13/` — юнит «Построения» (`constructions`),
    4 урока (`math-g7-u13-l01`…`l04`): окружность, построения циркулем и
    линейкой, угол и биссектриса, перпендикуляр и середина отрезка;
  - `content/math/grade-07/unit-14/` — юнит «Описательная статистика»
    (`descriptive-statistics`), 4 урока (`math-g7-u14-l01`…`l04`): таблицы и
    диаграммы, среднее, медиана и мода, размах; `line: vysotsky`;
  - `content/math/grade-07/unit-15/` — юнит «Случайная изменчивость»
    (`random-variability`), 3 урока (`math-g7-u15-l01`…`l03`): изменчивость,
    измерения и погрешности, повторные измерения;
  - `content/math/grade-07/unit-16/` — юнит «Вероятность» (`probability`),
    4 урока (`math-g7-u16-l01`…`l04`): случайные события, вероятность,
    равновозможные исходы, задачи;
  - 17 figure-блоков (`triangle`, `angle`, `parallel_lines`,
    `coordinate_points`, `bar_chart`, `histogram`) с `alt`/`desc`; формулы
    KaTeX; 5 классных + 4 домашних задания, ровно один `manual_review` в ДЗ;
  - Итог S-15a: **37 уроков**, всего в content/ — **119 уроков**; валидатор
    `domains.content.validate` — зелёный.
- **Sprint S-14 (контент: алгебра 7 класс, юниты 4–8 — 31 урок):**
  - `content/math/grade-07/unit-04/` — юнит «Степень с натуральным
    показателем» (`powers`), 6 уроков (`math-g7-u4-l01`…`l06`): степень и её
    свойства, одночлены, умножение и возведение в степень, графики $y=x^2$ и
    $y=x^3$;
  - `content/math/grade-07/unit-05/` — юнит «Многочлены» (`polynomials`),
    6 уроков (`math-g7-u5-l01`…`l06`): сумма и разность, умножение на
    одночлен и многочлен, вынесение общего множителя, преобразования;
  - `content/math/grade-07/unit-06/` — юнит «Формулы сокращённого умножения»
    (`multiplication-formulas`), 7 уроков (`math-g7-u6-l01`…`l07`): квадрат
    суммы/разности, разность квадратов, сумма и разность кубов, преобразования
    и вычисления;
  - `content/math/grade-07/unit-07/` — юнит «Системы линейных уравнений»
    (`linear-systems`), 7 уроков (`math-g7-u7-l01`…`l07`): понятие решения,
    графический метод, подстановка, сложение, задачи;
  - `content/math/grade-07/unit-08/` — юнит «Повторение курса 7 класса»
    (`review-7`), 5 уроков (`math-g7-u8-l01`…`l05`): выражения и уравнения,
    функции, степени и многочлены, ФСУ и системы, смешанный практикум;
  - 12 figure-блоков (параболы $y=x^2$, $y=x^3$, прямые в системах,
    number_line) с `alt`/`desc`; формулы KaTeX во всех текстовых полях;
    5 классных + 4 домашних задания в каждом уроке, ровно один
    `manual_review` в ДЗ;
  - Итог S-14: **31 урок**, всего в content/ — **82 урока**; валидатор
    `domains.content.validate` — зелёный.
- **Sprint S-13 (контент: алгебра 7 класс, базовая линия Макарычев — 21 урок):**
  - `content/math/grade-07/unit-01/` — юнит «Выражения, тождества»
    (`expressions`), 7 уроков (`math-g7-u1-l01`…`l07`): числовые выражения,
    выражения с переменными, сравнение значений, тождества, свойства действий,
    приведение подобных, раскрытие скобок; формулы KaTeX, figure `number_line`;
  - все уроки по lesson.v1: `textbookRefs` с `line: makarychev`,
    `level: base`, `sections`; 5 классных + 4 домашних задания, в каждом ДЗ —
    один `manual_review`; подсказки, `solutionSteps`, баллы и сложность.
  - `content/math/grade-07/unit-02/` — юнит «Уравнения с одной переменной»
    (`equations`), 7 уроков (`math-g7-u2-l01`…`l07`): уравнение и корни,
    линейное уравнение, перенос слагаемых, дробные коэффициенты, задачи
    с помощью уравнений, движение и обобщение.
  - `content/math/grade-07/unit-03/` — юнит «Функции. Линейная функция»
    (`linear-function`), 7 уроков (`math-g7-u3-l01`…`l07`): функция и область
    определения, вычисление значений, график и его чтение, $y = kx + b$,
    прямая пропорциональность, взаимное расположение графиков, прикладные
    задачи; в каждом уроке — figure `function_plot` с `alt`/`desc`.
  - Итог S-13: **21 урок** алгебры 7 класса, валидатор
    `domains.content.validate` — зелёный (51 урок в content/).

## [0.1.0] — 2026-12-01

**Первый релиз MVP: математика, 1 класс — полный цикл.**

### Added
- **Sprint S-11b (security-hardening: headers, CSP, rate-limit, e2e; Infra+BackEnd):**
  - `backend/app/security_headers.py` — middleware API-заголовков
    `X-Content-Type-Options`, `X-Frame-Options`, `Referrer-Policy`,
    `Permissions-Policy`, `Cross-Origin-Opener-Policy` на всех ответах,
    включая ошибки; HSTS — только prod-edge (`deploy/nginx`);
  - `frontend/Dockerfile` + `frontend/nginx.conf` — prod-образ фронтенда
    (`vite build` → nginx), CSP и security headers, SPA-fallback, прокси
    `/api/` → `api:8040`; dev-контур на 3210 не изменён;
  - `deploy/nginx/ruschool-edge.conf` — шаблон prod-edge: TLS, HTTP→HTTPS,
    HSTS, CSP, прокси; `deploy/nginx/README.md`;
  - `scripts/e2e.ps1` (KI-014 Fixed) — отдельный e2e-контур Playwright + axe
    в mock-режиме на порту 3221 (официальный образ Playwright, reset/cleanup
    артефактов, режимы `test`/`cleanup`, `-Local`); `e2e.yml` вызывает скрипт
    и публикует отчёт, `ci.yml` собирает prod-образ фронтенда;
  - `docs/runbooks/security.md` — runbook по headers/CSP/rate-limit/логам;
  - тесты `test_security_headers.py`, `test_ratelimit.py`, `test_log_hygiene.py`.
- **Sprint S-06 (загрузка решений в S3/MinIO и ревью учителя; BackEnd):**
  - миграции `s06_submissions` (таблица `submissions`: метаданные файла, статус
    uploaded/reviewed/rejected, verdict/comment/reviewed_at/by) и
    `s06_rls_submissions` (RLS: ученик — свои, учитель — ученики своих классов,
    admin — все);
  - `backend/app/storage.py` — S3-клиент на boto3 (endpoint/keys/region/path-style
    из env), отдельный публичный endpoint для подписи ссылок (`S3_PUBLIC_ENDPOINT`),
    идемпотентное создание bucket, приватная запись, подписанные ссылки
    с TTL; `MemoryStorage` для тестов;
  - `backend/domains/submissions/` — `POST /submissions` (multipart, whitelist
    JPEG/PNG/WebP/PDF, проверка сигнатуры, лимит 10 МБ, rate-limit, consent,
    лимит 3 загрузки на задание, ключ `submissions/{student}/{attempt|standalone}/
    {uuid}.{ext}`), `GET /submissions?status=` (очередь учителя/админа),
    `GET /submissions/{id}` (owner/teacher/admin, signed URL), `POST
    /submissions/{id}/review` (accepted/rejected, комментарий, аудит);
  - интеграция с попыткой: accepted засчитывает `points` задания `manual_review`,
    rejected — 0; балл попытки и mastery пересчитываются без инкремента попыток;
  - arq-задача `scan_submission` (заглушка проверки размера/MIME, read-only,
    идемпотентный job id), job id пишется в аудит загрузки;
  - новые коды ошибок `invalid_file_type`, `file_too_large`,
    `submission_limit_reached`, `submission_not_found`, `storage_error`;
  - тесты загрузки/ревью/очереди/RLS, истечения подписанной ссылки и сквозной
    сценарий manual_review → upload → review → прогресс; отчёт
    `docs/sprint-reports/S-06-2026-12-01.md`, TASK-S-06 закрыта (✅).
- **Sprint S-05 (API курсов, назначений, попыток и прогресса; BackEnd):**
  - миграции `s05_catalog_attempts` (courses/units/assignments/attempts/answers/
    progress, связи `lessons.course_id`/`unit_id`, нормализация `slug`) и
    `s05_rls_attempts` (RLS на attempts/answers/progress);
  - `backend/domains/content/` — каталог курсов/юнитов (`catalog.py`),
    расширенный CLI импорта: детерминированные UUID, канонические slug'и
    (`numbers-1-10`, `numbers-11-20`, `addition-subtraction-20`, `measurements`),
    30 уроков в 1 курсе и 4 юнитах; `lessons.slug` = стабильный id урока (KI-013);
  - `GET /api/v1/courses`, `GET /api/v1/courses/{id}` — каталог с units/lessons
    count и опубликованными уроками; `GET /api/v1/classes` — свои классы;
  - `backend/domains/assignments/` — `POST /assignments`, `GET /assignments/my`,
    `GET /classes/{id}/assignments`; BOLA владельца класса, `due_at`/статусы;
  - `backend/domains/attempts/` — `POST /attempts`, батч
    `POST /attempts/{id}/answers` (engine → вердикты, upsert по заданию),
    `POST /attempts/{id}/finish` (Σ баллов, раскрытие `correctAnswer`/
    `solutionSteps`), `GET /attempts/{id}` (owner/teacher/admin);
  - `backend/domains/progress/` — `GET /progress/my`, `GET /progress/student/{id}`,
    EMA-мастерство α=0.3, `attempts_count`, `last_activity_at`;
  - дашборд класса S-04 расширен реальными данными: `assignmentsCount`,
    `averageMastery`, `activeStudents`, прогресс по ученикам;
  - конверт ошибок KI-016: машиночитаемый `data.code` во всех ошибках
    (`validation_error`, `invalid_credentials`, `email_taken`, `unauthorized`,
    `refresh_invalid`, `forbidden`, `class_not_found`, `not_found`,
    `assignment_not_found`, `attempt_not_found`, `lesson_not_published`,
    `consent_required`) и handler для routing-404;
  - dev-seeds импортируют 30 уроков в каталог; тесты S-05 — каталог, назначения,
    попытки, прогресс, RLS, контракт кодов ошибок и сквозной сценарий
    (всего 96 `def test_*` / 108 pytest-кейсов); отчёт
    `docs/sprint-reports/S-05-2026-12-01.md`, TASK-S-05 закрыта (✅).
- **Sprint S-10 (контент: математика 1 класс, полный курс — 30 уроков):**
  - `content/math/grade-01/unit-01/` — юнит «Числа от 1 до 10. Нумерация.
    Сложение и вычитание», 8 уроков (`math-g1-u1-l01`…`l08`): счёт, сравнение
    чисел, знаки «+», «−», «=», сложение и вычитание в пределах 10, связь
    действий, простые задачи;
  - все уроки по lesson.v1: теория/пример/заметка (Markdown), 4–6 классных
    заданий, 3–4 домашних (в каждом — `manual_review` с загрузкой фото),
    подсказки-лестница, `solutionSteps`, баллы и сложность; типы заданий —
    `single_choice`, `multi_choice`, `numeric_input`, `ordering`, `matching`.
  - `content/math/grade-01/unit-02/` — юнит «Числа от 11 до 20. Нумерация»,
    7 уроков (`math-g1-u2-l01`…`l07`): десяток, образование и запись чисел
    11–20, разрядный состав, сравнение, сложение и вычитание без перехода
    через десяток.
  - `content/math/grade-01/unit-03/` — юнит «Сложение и вычитание в пределах
    20», 8 уроков (`math-g1-u3-l01`…`l08`): повторение, приёмы с переходом
    через десяток, табличные случаи, состав чисел, задачи в одно и два действия.
  - `content/math/grade-01/unit-04/` — юнит «Величины. Длина, масса, объём»,
    7 уроков (`math-g1-u4-l01`…`l07`): сантиметр и дециметр, измерение и
    сравнение длин, килограмм, литр, приборы измерения, задачи с величинами.
  - Итог S-10: **30 уроков** математики 1 класса, валидатор
    `domains.content.validate` — зелёный (30/30).
- **Sprint S-12b (KaTeX и figure-блоки lesson.v1 v1.2):**
  - зависимости `katex`, `react-markdown`, `remark-math`, `rehype-katex`,
    `rehype-sanitize`; KaTeX и фигуры попадают только в async-чанк урока;
  - `frontend/src/features/lesson/MarkdownMath.tsx` — единый рендер
    `$...$`/`$$...$$` с `output: "htmlAndMathml"`, санитизацией MathML/HTML
    и fallback исходного текста для некорректного TeX (`console.warn`,
    урок не падает); используется в блоках, prompt, options, hints,
    solutionSteps, feedback, objectives и подписях фигур;
  - `frontend/src/features/lesson/FigureBlock.tsx` — SVG для 8 kinds
    (`function_plot`, `coordinate_points`, `number_line`, `triangle`,
    `angle`, `parallel_lines`, `bar_chart`, `histogram`): сетка/оси,
    подписи, точки, `alt`/`desc` → `<title>`/`<desc>`, print-CSS;
  - `frontend/src/features/lesson/math/expression.ts` — tokenizer +
    shunting-yard без `eval`/`new Function`: `+ - * / ^ ( )`, `x`, числа,
    `sin cos tan sqrt abs`, `pi`, `e`, радианы; лимиты 256 символов и
    200 точек, ошибка → плашка «Не удалось построить график»;
  - мок-фикстура урока: display-формула, формулы в prompt/options/hints/
    solutionSteps, 3 figure-блока (линейная функция, треугольник,
    гистограмма) для тестов и e2e; `content/` не изменялся;
  - бюджет обновлён под S-12b: main entry ≤130 kB gzip (факт 102,6),
    lesson route JS ≤160 kB gzip (факт 128,8); `npm run budget` проверяет
    оба лимита;
  - Vitest: 120 тестов (парсер и отказ eval, 8 снапшотов фигур, TeX
    inline/display/fallback, санитизация); e2e `math-render.spec.ts` и
    axe на уроке с формулами/фигурами.
- **Sprint S-11a (a11y-аудит, мобильная вёрстка, производительность):**
  - a11y-аудит всех маршрутов (`/`, `/login`, `/join`, `/register`,
    `/dashboard`, `/lesson/:id`, `/homework`, `/teacher`, 404): axe
    critical **и** serious — 0;
  - skip-link остаётся первым в Tab-порядке (фокус `main` только при
    SPA-переходе, не на первом рендере); `Alert` получил явные
    `aria-live`/`aria-atomic`, вердикты и подсказки объявляются;
  - мобильная вёрстка 320–768px: таблица класса в горизонтальном
    scroll-регионе с клавиатурным фокусом, формы назначения/ревью
    укладываются в узкий экран, sticky-шапка не перекрывает задание
    (scroll-offset), skip-link и 200 % текста без горизонтального скролла;
  - все интерактивные элементы на проверенных страницах ≥ 44px
    (radio/checkbox — через крупную label-область);
  - ленивые маршруты (`React.lazy` + `Suspense`) — 16 JS-чанков,
    стартовый `index` 104,1 kB gzip, сумма 117,6 kB gzip;
  - `frontend/scripts/check-bundle-budget.mjs` + `npm run budget` — гейт
    JS gzip ≤ 130 kB; кэш `GET /lessons/{id}` исключает повторные запросы
    (StrictMode/возврат в урок);
  - `frontend/e2e/a11y-all.spec.ts`, `keyboard-a11y.spec.ts`,
    `mobile-a11y.spec.ts` — axe на всех маршрутах, клавиатурный journey
    (skip-link, формы, модальное окно, виджеты), мобильные проверки;
  - Vitest: live-регионы `Alert`, кэш урока в API-фасаде.
- **Sprint S-09 (задания и кабинет учителя на реальном API):**
  - `frontend/src/shared/api/` — реальные контракты S-05/S-06: классы
    (`ownerTeacherId` → `teacherId`, `items`), каталог курсов, назначения,
    попытки (`answers`, `GET /attempts/{id}`), загрузки `POST /submissions`
    (multipart), очередь и ревью, прогресс; адаптеры урока из вложенного
    `content`;
  - поддержка `FormData` в транспорте и клиенте (401-refresh сохраняется),
    `/auth/me` вместо `/me`, `refresh` без профиля (TokenOut S-04);
  - маппинг `data.code` → дружелюбные RU-тексты (`validation_error`,
    `forbidden`, `file_too_large`, `invalid_file_type`, …), тесты;
  - `frontend/src/features/assignments/` — страница «Мои задания»:
    classwork/homework, `due_at`, статусы pending/completed/overdue,
    мастерство, переход в урок с `assignmentId`;
  - плеер: выбор набора classwork/homework, вердикты через батч
    `POST /attempts/{id}/answers`, реальная загрузка `manual_review` в
    `POST /submissions`, finish + `GET /attempts/{id}`, разбор только после
    finish;
  - `frontend/src/features/teacher/` — кабинет на реальном API: дашборд
    класса, создание назначения, список назначений, очередь ревью,
    превью по `signedUrl`, форма accepted/rejected с комментарием;
  - `frontend/e2e/teacher-cabinet.spec.ts`, `a11y-cabinet.spec.ts` —
    сквозной путь «ученик сдаёт работу → учитель принимает» и axe-ворота
    новых страниц;
  - мок-слой расширен по контрактам S-05/S-06 для e2e: назначения,
    батч ответов, загрузки, ревью, дашборд, курсы, прогресс.
- **Sprint S-08 (плеер урока, контракт-first):**
  - `frontend/src/shared/api/lessonTypes.ts` — DTO урока (`LessonDetail`,
    `LessonExercise` без правильных ответов), ответов (`AnswerPayload`),
    вердикта (`CheckResult`) и попытки (`Attempt`, `AttemptResult`);
  - `frontend/src/shared/api/mock/lessonFixture.ts` — фикстура
    `content/math/grade-01/unit-01/lesson-01.json` (read-only) с публичным DTO
    без `check`/`solutionSteps`; ручная работа `hw-04` добавлена как `ex-06`,
    чтобы на одной фикстуре работали все типы S-08;
  - `frontend/src/shared/api/mock/lessonEngine.ts` — мок-имитация серверного
    engine (ADR-003): numeric с запятой/точкой, choice_set/order/matching с
    частичным баллом, `manual_review` без автооценки, штраф −25 % за подсказку;
  - `frontend/src/shared/api` — `GET /lessons/{id}`, `POST /lessons/{id}/check`,
    `POST /attempts`, `POST /attempts/{id}/finish` в фасаде и моках;
    `solutionSteps` выдаются только в результате завершённой попытки;
  - `frontend/src/shared/api/lesson-contract.test.ts` — контрактные тесты
    (скрытие ответов, вердикты, подсказки, partial, manual_review, finish);
  - `frontend/src/features/lesson/` — плеер `/lesson/:id`: Markdown-блоки
    theory/example/note и медиа-заглушка, виджеты single_choice,
    multi_choice, numeric_input (запятая/точка), ordering (кнопки и
    drag-and-drop), matching, manual_review (JPEG/PNG/WebP/PDF ≤ 10 МБ,
    превью); мгновенная обратная связь от API, лестница подсказок со
    счётчиком и −25 %, «мастерство», завершение попытки и экран результата
    с `solutionSteps` только после finish;
  - `frontend/src/features/lesson/*.test.tsx` — Vitest виджетов, Markdown,
    лестницы подсказок, экрана результата и виджета мастерства;
  - `frontend/src/shared/i18n/ru.ts` — RU-строки плеера; дашборд ведёт на
    реальный `math-g1-u1-l01`;
  - `frontend/e2e/lesson-player.spec.ts` — сквозной путь: вход ученика,
    решение всех типов на фикстуре, подсказка, finish, разбор; проверки
    «неверный ответ не раскрывает ответ» и клавиатурного фокуса;
  - `frontend/e2e/a11y-lesson.spec.ts` — axe-ворота `0 critical` на плеере
    (включая раскрытую подсказку и вердикт).
- **Sprint S-07 (web-оболочка, ui-kit, auth-экраны; UI, контракт-first):**
  - `frontend/src/shared/i18n/` — словарь RU (`ru.ts`, типизированные ключи,
    подстановки `{name}`), `I18nProvider`/`useT`, форматирование дат; UI-строки
    в компонентах не хардкодятся (ADR-007);
  - `frontend/src/shared/ui/` — ui-kit: `Button`, `Input`, `Card`, `Alert`,
    `Spinner`, `Modal`; тач-цели ≥ 44px (`--tap-target`), видимый фокус,
    контраст WCAG AA, семантика/aria, ловушка фокуса и Escape в модальном окне;
  - `frontend/src/shared/api/` — typed fetch-обёртка под конверт SPEC § 1:
    Bearer, авто-refresh при 401 с дедупликацией, единый `ApiError`
    (`status`, `code`, `message`), сетевые ошибки; `createApi` — фасад
    контрактов SPEC § 2 (`auth/register`, `auth/login`, `auth/refresh`,
    `auth/logout`, `me`, `classes`, `classes/join`);
  - `frontend/src/shared/api/mock/` — типизированный мок-слой по SPEC § 2
    (демо: учитель `teacher@ruschool.dev`/`teacher123`, ученик `MAT-1A`/`masha`),
    переключение `VITE_API_MODE=mock|real` без правок экранов;
  - `frontend/src/shared/api/*.test.ts` — Vitest контрактов клиента и моков
    (refresh-flow, ошибки, инвайт-код, классы).
  - `frontend/src/shared/ui/*.test.tsx` — Vitest-тесты компонентов и статическая
    проверка тач-целей.
  - `frontend/src/features/auth/` — `AuthProvider` (восстановление сессии через
    `/auth/refresh`, реакция на `unauthorized`), guard'ы `RequireAuth`/
    `PublicOnly`, формы входа взрослого, входа ученика по инвайт-коду и
    регистрации учителя/родителя с клиентской валидацией, ошибками API и
    состояниями загрузки; `validation.test.ts` — покрытие правил валидации.
  - `frontend/src/app/` — оболочка SPA: `AppLayout` (skip-link, шапка с
    навигацией по ролям, `main#main` с переносом фокуса, футер, модальное окно
    помощи), маршруты `/`, `/login`, `/join`, `/register`, `/dashboard`,
    `/lesson/:id`, `/homework`, `/teacher`, 404; `document.title` по маршруту;
  - `frontend/src/pages/` — экраны MVP: главная, дашборд роли, урок-заглушка,
    домашние задания, кабинет учителя с инвайт-кодами классов, 404;
  - `frontend/src/App.test.tsx` — интеграционные тесты оболочки: публичная
    главная, guard защищённых маршрутов, вход ученика по инвайт-коду, ошибка
    пароля, валидация формы, регистрация, кабинет учителя, 404;
  - `frontend/playwright.config.ts`, `frontend/e2e/` — каркас сквозных тестов
    на мок-API (порт 3221, `VITE_API_MODE=mock`): путь ученика по инвайт-коду,
    запрет кабинета учителя, вход/выход учителя, ошибки формы и axe-ворота
    `0 critical` на `/login`, `/join`, `/register`.
- **Sprint S-04 (auth, классы, consent, RLS, аудит; BackEnd):**
  - `backend/domains/auth/` — Argon2id-пароли, access-JWT 15 мин, opaque refresh
    30 дней (HttpOnly-cookie, в БД только SHA-256-хэш), ротация + reuse-detection
    с отзывом всех сессий, logout, Redis rate-limit/lockout (5/мин на аккаунт);
    staff/parent входят по email, ученик — по инвайт-коду класса + логину (без email);
    `GET /api/v1/auth/me`, `PATCH /api/v1/admin/users/{id}/role` (только admin);
  - `backend/domains/classes/` — классы учителя (grade 1–11, уникальный `invite_code`),
    `POST /classes`, `POST /classes/join` (идемпотентно), `GET /classes/{id}/members`,
    `GET /classes/{id}/dashboard`, `POST /classes/{id}/invite`; BOLA: чужой класс → 403;
  - `backend/domains/consent/` — `parent_links`, история согласий
    (`granted_at`/`revoked_at`, без удаления), `POST /consents`, `POST /consents/revoke`,
    `GET /consents/status`; consent enforcement: child/teen без действующего
    `personal_data` получает 403 на задания;
  - `backend/domains/audit/` — `audit_logs` (actor_id, action, target, at, meta JSONB);
    записи входов, смены ролей, действий классов и согласий без ПДн и текстов решений;
  - RLS (ADR-004): политики на `class_members`/`parent_links`/`consents`,
    `FORCE ROW LEVEL SECURITY`, непривилегированная роль `ruschool_app` и
    транзакционный контекст `app.current_user_id/role` в `db/session.py`;
  - миграции `s04_core_schema` и `s04_rls_isolation` (Alembic head `s04_rls_isolation`);
  - `GET /api/v1/lessons/{id}` — урок без `check`/`solutionSteps`; RBAC и consent
    enforcement на `GET /lessons/{id}` и `POST /lessons/{id}/check`, draft виден
    только teacher/admin;
  - идемпотентные dev-seeds: admin/teacher/parent/student1/student2, класс
    `DEMO2026`, связь родителя и согласие student1;
  - тесты auth/классов/consent/RLS/уроков — 73 `def test_*` / 84 pytest-кейса,
    включая кросс-тенантные 403 и RLS-изоляцию; отчёт
    `docs/sprint-reports/S-04-2026-12-01.md`, TASK-S-04 закрыта (✅).
- **Sprint S-03 (engine проверки заданий, BackEnd):**
  - `backend/engine/` — чистый детерминированный engine (ADR-003):
    `models.py` (`Answer`, `Verdict`), `errors.py`, `service.py`
    (`check(exercise, answer, hints_used=0, *, subject, reveal_answer)`);
  - `backend/engine/checkers/` — numeric (Decimal, запятая/точка/Unicode-пробелы,
    tolerance), fraction (эквивалентность, `requireSimplified`, знаменатель 0 →
    incorrect), choice, choice_set (дедупликация индексов, пропорциональный балл
    с вычетом ошибочных выборов), ordering (балл за позиции), matching (балл за
    пары), text (`lower_trim`, ё/е для `russian`), manual (`manual_review`);
  - баллы: `points` × доля верных элементов, −25 % за подсказку, не ниже 0;
    `correctAnswer` скрыт по умолчанию и раскрывается только по политике;
  - `POST /api/v1/lessons/{id}/check` — урок из `lessons` (S-02), ответ в
    конверте `{success,data,message}`, ошибки 404/422 в том же конверте;
  - golden-тесты SPEC § 3.1 + расширения (мусор/пустота, отрицательные и
    большие числа, Unicode-пробелы, детерминизм 100 прогонов), API-тесты на
    примере урока; `pytest-cov` в dev-зависимостях, гейт покрытия engine ≥ 90 %
    (факт 97,66 %, 59 passed);
  - отчёт `docs/sprint-reports/S-03-2026-11-30.md`, TASK-S-03 закрыта (✅),
    заведён KI-013 (slug vs lesson.id).
- **Sprint S-02 (контент-схема lesson.v1, BackEnd):**
  - `backend/domains/content/models.py` — pydantic-модели `Lesson`, `Block`,
    `Exercise`, `CheckSpec`, `TextbookRef`, `Pair`: все поля, enum'ы и
    ограничения `lesson.v1.schema.json`; лишние поля запрещены;
  - `jsonschema` добавлен в dev-зависимости, hash-lock пересобран
    (`pip-compile --generate-hashes --extra dev`, RULES § 5.7);
  - `backend/tests/test_schema_pydantic_sync.py` (KI-008 Fixed) — пример урока
    и негативные кейсы проверяются JSON Schema + pydantic; контракты схемы и
    моделей сравниваются, искусственное расхождение падает тест (13 passed);
  - `backend/domains/content/schema.py` — загрузчик эталонной схемы и
    `RUSCHOOL_CONTENT_ROOT` для контейнера, где смонтирован только `backend/`;
  - `backend/domains/content/validate.py` — CLI `python -m domains.content.validate
    content/`: обход уроков, schema+pydantic, метод-линты (уникальность id,
    hints для medium/hard, points > 0, ответ не раскрыт в prompt/options);
    `backend/tests/test_content_validation.py` — гейт «весь content/ валиден»
    и негативные кейсы (14 passed);
  - миграция `s02_lesson_content` (таблица `lessons`: id UUID, unit_id/slug,
    title, content_json JSONB, schema_version INT, status с CHECK
    draft/review/published) и CLI `python -m domains.content.import_lessons
    content/ --status published` — upsert по id урока; интеграционный тест
    импорта (всего 32 backend-теста зелёные);
  - отчёт `docs/sprint-reports/S-02-2026-11-30.md`, TASK-S-02 закрыта (✅);
    заведён **KI-012** (локальный CI не видит `content/` — предложение Infra).
- **Конвенция `docs/tasks/`:** копируемые промпты задач (TASK-S-01…S-03) со
  статусами и ссылками на отчёты; правило RULES § 7.4, протокол команды обновлён.
- **Sprint S-01 (каркас монорепо, Infra):**
  - `backend/`: FastAPI-приложение (Python 3.12) — `app/` (main, config, schemas,
    routers/health, worker-заглушка arq), `domains/` и `engine/` (заглушки),
    `db/` (SQLAlchemy async, seeds-заглушка), `migrations/` (Alembic, baseline
    `s01_baseline`), `tests/` (healthz/readyz + smoke, 4 теста);
  - эндпоинты `GET /healthz` → `{status, db, redis}`, `GET /api/v1/readyz` →
    конверт `{success, data, message}` с `{status, migrationsUpToDate}` (SPEC § 1),
    Swagger `/docs`;
  - hash-lock `backend/requirements.lock` (`pip-compile --generate-hashes --extra dev`
    в контейнере, RULES § 5.7), `backend/Dockerfile` (python:3.12-slim, non-root);
  - backend-гейты в контейнере: ruff + mypy strict (0 замечаний) + pytest (4 passed);
    конверт `Envelope` на PEP 695, `path_separator=os` в Alembic;
  - `frontend/`: React 19 + TypeScript (strict) + Vite 7, оболочка-заглушка «ai-ruschool»
    (RU), Vitest (2 теста), `package-lock.json`; dev-порт 3210, прокси `/api` → api;
  - `docker-compose.dev.yml`: db (postgres:17, 5441), redis (redis:7-alpine, 6388),
    minio (bitnamilegacy/minio, 9040/9041 — KI-009), api (8040), worker (arq),
    web (3210), migrate/seed (run-профиль tools); контейнеры `ruschool-*`,
    сеть `ruschool-net`, volumes `ruschool_pgdata/ruschool_redisdata/ruschool_miniodata`,
    healthcheck'и; порты строго ADR-008; MinIO dev-образ запиннен по digest,
    web-контейнер использует `npm ci` (package-lock неизменен);
  - `scripts/ci.ps1` (backend-контур в контейнере: compose config → alembic → seeds →
    ruff → mypy → pytest), `scripts/doc_lint.py` (Python 3.11+: относительные ссылки,
    единая версия, счётчики тестов/миграций, CHANGELOG [Unreleased]);
  - `.github/workflows/ci.yml` (backend c pg+redis-сервисами, frontend Vitest/tsc/build,
    gitleaks, docker build) и `e2e.yml` (каркас-заглушка до S-07);
  - README: быстрый старт (dev), счётчики гейтов для doc-lint (RULES § 3.9),
    активные CI-бейджи (ci/e2e);
  - remote `iilmchat/ai-ruschool` (public — решение пользователя через Lead),
    push ветки feat/s-01, PR #1; secret scanning + push protection + dependabot
    security updates включены; gitleaks-скан истории чистый (11 commits);
  - отчёт `docs/sprint-reports/S-01-2026-11-30.md`; TASK-S-01 закрыт (✅);
    CI на PR #1 зелёный (backend/frontend/secrets/images, e2e-каркас).
- **Sprint S-00 (bootstrap):** инициализирован git-репозиторий; создан полный
  комплект документации по аналогии с IIChatTools с инженерным процессом
  ai_chessclass:
  - `README.md`, хаб `docs/README.md`, `docs/ROADMAP.md` (классы × предметы);
  - `docs/development/ARCHITECTURE.md` (стек, слои, модель данных, потоки,
    ADR-001…ADR-009), `RULES.md`, `SPEC.md` (контракты API/DTO/DDL-эскиз),
    `RELEASES.md`, `adr/README.md`, `v0.1/DESIGN.md` (MVP «Математика, 1 класс»);
  - `docs/KNOWN_ISSUES.md` (KI-001…KI-008), `docs/TODO_KI.md`,
    `docs/TODO_DESIGN_SPRINTS.md` (S-01…S-26, 6 этапов);
  - `docs/CONTENT_MODEL.md` + `content/schema/lesson.v1.schema.json` +
    пример урока `content/math/grade-01/unit-01/lesson-01.json`;
  - `docs/qa/MANUAL_TESTING_GUIDE.md`, `docs/qa/TESTING_STRATEGY.md`;
  - `docs/user_guide/USER_GUIDE.md` (черновик);
  - промпты команды: `docs/agents/` (Lead, Infra/DevOps, UI, BackEnd, TechWriter);
  - отчёт `docs/sprint-reports/S-00-2026-11-30.md`;
  - `.gitignore`, `.gitattributes`, `.editorconfig`, `.env.example`.

### Changed
- **S-11b:** rate-limit/lockout вынесены в настройки `RATELIMIT_*`
  (`backend/app/config.py`; дефолты прежние — 5/мин на аккаунт, lockout 10 мин,
  50/мин на IP, 10/мин регистрации и загрузок); per-account lockout настраивается
  env; код ошибки 429 в конверте — `rate_limited` (SPEC § 1).

### Fixed
- **Демо-аккаунты (S-05):** seeds используют `@ruschool.dev` вместо
  `@ruschool.local` — `email-validator` отклоняет special-use домены, из-за
  чего вход демо-пользователей давал 422 `validation_error`.
- **KI-013 (S-05):** `lessons.slug` теперь хранит стабильный id урока
  (`math-g1-u1-l01`), а не имя файла; миграция `s05_catalog_attempts`
  нормализует существующие строки, импорт пишет `lesson.id`, поиск в
  `/check` и `GET /lessons/{id}` принимает slug/id/UUID единообразно.
- **KI-016 (S-05):** конверт ошибок backend отдаёт машиночитаемый `data.code`
  (`validation_error`, `invalid_credentials`, `email_taken`, `unauthorized`,
  `refresh_invalid`, `forbidden`, `class_not_found`, `not_found`,
  `assignment_not_found`, `attempt_not_found`, `lesson_not_published`,
  `consent_required`); добавлен handler для routing-404; контрактные тесты.
- **KI-007 (S-04, техническая часть):** закрыты технические меры приватности детей —
  минимум ПДн у ученика, Argon2id, RLS-изоляция, история родительских согласий,
  consent enforcement и аудит без ПДн. Юр-модель 152-ФЗ выделена в **KI-015** (Open,
  до публичного релиза): политика, retention/DSAR, хостинг ПДн в РФ.
- **KI-012 (S-02, интеграция Lead):** `docker-compose.dev.yml` — `./content:/srv/content:ro`
  и `RUSCHOOL_CONTENT_ROOT=/srv/content` добавлены в api/worker/migrate/seed;
  локальный `scripts/ci.ps1` зелёный (ruff/mypy 0, pytest 32 passed).
- **Схема lesson.v1 (S-02, Lead по предложению BackEnd):** объект `check` получил
  `additionalProperties: false`; пробелы контрактов schema↔pydantic закрыты
  (KNOWN_CONTRACT_GAPS пуст), тест-синхронизация зелёный.

### Security
- **S-11b — security-заголовки API:** `X-Content-Type-Options: nosniff`,
  `X-Frame-Options: DENY`, `Referrer-Policy: strict-origin-when-cross-origin`,
  `Permissions-Policy` (минимальный), `Cross-Origin-Opener-Policy: same-origin`
  на всех ответах API (включая ошибки); HSTS выставляет только prod-edge.
- **S-11b — CSP фронтенда:** prod-like nginx и `deploy/nginx` отдают
  `default-src 'self'; script-src 'self'; style-src 'self' 'unsafe-inline';
  img-src 'self' data: blob:; connect-src 'self'; frame-ancestors 'none';
  base-uri 'self'; form-action 'self'`.
- **S-11b — гигиена логов:** audit-мета пишется по белому списку полей
  (`app/logging_hygiene.py`), тексты решений/ПДн/токены не попадают в аудит;
  JWT/Bearer/секретные поля маскируются в логах и сообщениях ошибок.

### Documented
- **ADR-012 — математическая визуализация (Lead, 2026-12-01):** формулы — KaTeX
  (~30 KB gz, MathML-выход, remark-math + sanitize) во всех текстовых полях;
  графики/чертежи — декларативный `figure` JSON в `lesson.v1` **v1.2** (8 kinds:
  function_plot, coordinate_points, number_line, triangle, angle, parallel_lines,
  bar_chart, histogram), рендер собственным SVG-компонентом, `expr` — ограниченный
  парсер без `eval`. Схема + pydantic синхронизированы; CONTENT_MODEL § 2.2.
- **Приоритет 7 класса (Lead/пользователь):** ROADMAP — v0.2.0 = 7 класс
  (алгебра 1–3, 4–8, геометрия, вероятность + math-rendering); 2–6 → v0.2.1;
  8–11 → v0.2.2. План спринтов: S-12b (platform), S-13/S-14 (алгебра 7),
  S-15 (геометрия+вероятность+CAS), S-16 (релиз v0.2.0).
- **Методическая база ФПУ 2026/27 (METHODOLOGY, Lead):** действующий перечень —
  приказ Минпросвещения № 436 от 22.06.2026 (изменения № 649 от 21.09.2026,
  редакция с 01.11.2026); приказ № 495 (2025) утратил силу. Карта линий
  математики (базовая/углублённая) по классам; правила выбора линии.
  Решения: v0.1.0 — только базовая линия Моро (1 класс); Петерсон — v0.2.0;
  «Финансовая грамотность» 2–4 — отдельный мини-курс. Схема `lesson.v1` v1.1
  (additive): `textbookRefs[].line/level/edition/parts/sections`; pydantic
  синхронизирован; 30 уроков размечены (`moro`/`base`); CONTENT_MODEL § 2.1;
  ROADMAP v0.2.0 уточнён по линиям; KI-017 → Documented (издание зафиксировано,
  локатор — разделы, страницы ориентировочны).
- **ADR-001:** стек наследуется от production-проекта `ai_chessclass`
  (Python 3.12 + FastAPI, React 19 + Vite, PostgreSQL 17, Redis + arq);
  структура документации — от `IIChatTools`.
- **KI-001…KI-008:** стартовые риски и ограничения зафиксированы в реестре
  (кодовый каркас, лицензии учебников, OCR, remote/CI, CAS, приватность детей).
- **KI-009:** официальные образы MinIO удалены с Docker Hub; dev — frozen
  bitnamilegacy (pinned digest); prod-решение Lead до S-06 (ADR-006 обновлён).
- **KI-010:** инцидент параллельной работы двух агентов в одном worktree
  (S-01/S-02); refs восстановлены, работа S-02 сохранена, утечек нет;
  профилактика — RULES § 5.9 (один worktree = один активный агент).
- **Видимость репо:** `iilmchat/ai-ruschool` — public (решение пользователя);
  secret scanning + push protection + dependabot включены; биллинг-блокер
  Actions на private снят.
- **ИИ-контур спроектирован (этап G, S-27…S-31):** ADR-010 (LLM-шлюз: провайдеры
  зарубежные/локальные LM Studio+Ollama/РФ YandexGPT+GigaChat, ключи, квоты,
  fallback, PII-маскирование), ADR-011 (ассистент не решает за ученика и не
  повторяет урок; ИИ-учитель проверяет и даёт флаги античита, решение за
  учителем); админка (S-30); KI-011 (юр-модель LLM/ПДн); SPEC § 7 эскиз;
  ROADMAP/план обновлены (7 этапов, 31 спринт).

