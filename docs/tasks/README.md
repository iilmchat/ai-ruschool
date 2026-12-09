# docs/tasks — задачи агентам (копируемые промпты)

**Обновлено:** 2026-11-30
**Назначение:** каждая задача спринта живёт отдельным файлом `TASK-S-XX.md`.
Файл содержит готовый промпт — его можно скопировать и передать агенту
(в чат или через суб-агента). После выполнения агент (или Lead при интеграции)
отмечает статус и ссылку на отчёт.

---

## Формат файла

```markdown
# TASK S-XX — <название>
**Статус:** ⬜ Не начата | 🔶 В работе | ✅ Выполнена | ⛔ Заблокирована
**Владелец:** <агент> · **Зависимости:** <S-YY или нет>
**Отчёт:** <ссылка на docs/sprint-reports/S-XX-YYYY-MM-DD.md — заполняется при закрытии>
**Коммит/ветка:** <ветка задачи; заполняется при закрытии>

## Текст задачи (скопировать агенту)
<полный самодостаточный промпт>
```

## Правила

1. **Одна задача = один спринт (или его часть) = один владелец** (RULES § 8).
   Параллельный запуск задач с пересекающимися файлами запрещён.
2. Промпт самодостаточен: роль-файл + онбординг-пак + задача + DoD + отчётность.
   Факты о проекте агент берёт из репозитория, не из промпта (RULES § 8.5).
3. Старт задачи: владелец → 🔶. Финиш: ✅ + ссылка на отчёт + ветка/коммит.
   Если агент работает в своей ветке и файл задачи там ещё не существует —
   статус проставляет **Lead при интеграции**.
4. Блокер → ⛔ + причина + ссылка на KI; задача не закрывается без отчёта.
5. Задачи создаёт Lead из `docs/TODO_DESIGN_SPRINTS.md`; нумерация совпадает
   со спринтами (TASK-S-01 ↔ S-01). Часть спринта — суффикс (TASK-S-10a).
6. Изменение текста задачи после старта — только через Lead (как отклонение).

## Реестр

| Задача | Спринт | Владелец | Статус | Отчёт |
| :--- | :--- | :--- | :--- | :--- |
| [TASK-S-01](TASK-S-01.md) | Каркас монорепо + CI | Infra | ✅ Выполнена | [S-01-2026-11-30.md](../sprint-reports/S-01-2026-11-30.md) |
| [TASK-S-02](TASK-S-02.md) | Контент-схема + валидатор | BackEnd | ✅ Выполнена | [S-02-2026-11-30.md](../sprint-reports/S-02-2026-11-30.md) |
| [TASK-S-03](TASK-S-03.md) | Engine проверки MVP | BackEnd | ✅ Выполнена | [S-03-2026-11-30.md](../sprint-reports/S-03-2026-11-30.md) |
| [TASK-S-04](TASK-S-04.md) | Auth, классы, consent, RLS | BackEnd | ✅ Выполнена (worktree ai-ruschool) | [S-04-2026-12-01.md](../sprint-reports/S-04-2026-12-01.md) |
| [TASK-S-07](TASK-S-07.md) | Web-оболочка + ui-kit + auth-экраны (контракт-first) | UI | ✅ Выполнена (worktree ai-ruschool-ui) | [S-07-2026-12-01.md](../sprint-reports/S-07-2026-12-01.md) |
| [TASK-S-08](TASK-S-08.md) | Плеер урока: виджеты, подсказки, результат | UI | ✅ Выполнена (worktree ai-ruschool-ui) | [S-08-2026-12-01.md](../sprint-reports/S-08-2026-12-01.md) |
| [TASK-S-10](TASK-S-10.md) | Контент: математика 1 класс (≥30 уроков) | контент-агент | ✅ Выполнена (worktree ai-ruschool-content) | [S-10-2026-12-01.md](../sprint-reports/S-10-2026-12-01.md) |
| [TASK-S-05](TASK-S-05.md) | API: курсы, назначения, попытки, прогресс | BackEnd | ✅ Выполнена (worktree ai-ruschool) | [S-05-2026-12-01.md](../sprint-reports/S-05-2026-12-01.md) |
| [TASK-S-06](TASK-S-06.md) | Загрузка решений + ревью учителя | BackEnd | ✅ Выполнена (worktree ai-ruschool) | [S-06-2026-12-01.md](../sprint-reports/S-06-2026-12-01.md) |
| [TASK-S-09](TASK-S-09.md) | Домашние задания и кабинет учителя (реальный API) | UI | ✅ Выполнена (worktree ai-ruschool-ui) | [S-09-2026-12-01.md](../sprint-reports/S-09-2026-12-01.md) |
| [TASK-S-11a](TASK-S-11a.md) | A11y-аудит, перф, мобильная вёрстка | UI | ✅ Выполнена (worktree ai-ruschool-ui) | [S-11a-2026-12-01.md](../sprint-reports/S-11a-2026-12-01.md) |
| [TASK-S-11b](TASK-S-11b.md) | Security-hardening: headers/CSP/rate-limit, e2e.ps1 | Infra+BackEnd | ⬜ Готова к старту (основной worktree) | — |
| [TASK-S-12b](TASK-S-12b.md) | Math rendering: KaTeX + figure-блоки (SVG) | UI | ✅ Выполнена (worktree ai-ruschool-ui) | [S-12b-2026-12-01.md](../sprint-reports/S-12b-2026-12-01.md) |
| [TASK-S-12](TASK-S-12.md) | Приёмка MVP и релиз v0.1.0 | Lead | ✅ Выполнена | [S-12-2026-12-01.md](../sprint-reports/S-12-2026-12-01.md) |
| [TASK-S-13](TASK-S-13.md) | 7 класс, алгебра, юниты 1–3 (выражения, уравнения, линейная функция) | контент-агент | ✅ Выполнена (worktree ai-ruschool-content) | [S-13-2026-12-01.md](../sprint-reports/S-13-2026-12-01.md) |
| [TASK-S-14](TASK-S-14.md) | 7 класс, алгебра, юниты 4–8 (степени, многочлены, ФСУ, системы) | контент-агент | ✅ Выполнена (worktree ai-ruschool-content) | [S-14-2026-12-01.md](../sprint-reports/S-14-2026-12-01.md) |
| [TASK-S-15a](TASK-S-15a.md) | 7 класс: геометрия + вероятность (37 уроков) | контент-агент | ✅ Выполнена (worktree ai-ruschool-content) | [S-15a-2026-12-01.md](../sprint-reports/S-15a-2026-12-01.md) |
| [TASK-S-15b](TASK-S-15b.md) | CAS `expression` + линты валидатора (KI-020) | BackEnd | ✅ Выполнена (основной worktree) | [S-15b-2026-12-01.md](../sprint-reports/S-15b-2026-12-01.md) |
| [TASK-S-16](TASK-S-16.md) | Приёмка 7 класса и релиз v0.2.0 | Lead | ✅ Выполнена | [S-16-2026-12-02.md](../sprint-reports/S-16-2026-12-02.md) |
| [TASK-S-16d](TASK-S-16d.md) | Семантические `marks` в FigureBlock (v0.2.1, KI-022) | UI | ✅ Выполнена (worktree ai-ruschool-ui) | [S-16d-2026-12-02.md](../sprint-reports/S-16d-2026-12-02.md) |
| [TASK-S-16a](TASK-S-16a.md) | 2 класс, математика (Моро, база), 4 юнита ≥30 уроков | контент-агент | ✅ Выполнена (worktree ai-ruschool-content) | [S-16a-2026-12-02.md](../sprint-reports/S-16a-2026-12-02.md) |
| [TASK-S-16b](TASK-S-16b.md) | 3 класс, математика (Моро, база), 4 юнита ≥31 урок | контент-агент | ✅ Выполнена (worktree ai-ruschool-content) | [S-16b-2026-12-02.md](../sprint-reports/S-16b-2026-12-02.md) |
| [TASK-S-16c](TASK-S-16c.md) | 4 класс, математика (Моро, база), 4 юнита ≥31 урок | контент-агент | ✅ Выполнена (worktree ai-ruschool-content) | [S-16c-2026-12-02.md](../sprint-reports/S-16c-2026-12-02.md) |
| [TASK-S-16e](TASK-S-16e.md) | 5 класс, математика (Виленкин, база), 4 юнита ≥31 урок | контент-агент | ✅ Выполнена (worktree ai-ruschool-content) | [S-16e-2026-12-02.md](../sprint-reports/S-16e-2026-12-02.md) |
| [TASK-S-16f](TASK-S-16f.md) | 6 класс, математика (Виленкин, база), 4 юнита ≥31 урок | контент-агент | ✅ Выполнена (worktree ai-ruschool-content) | [S-16f-2026-12-02.md](../sprint-reports/S-16f-2026-12-02.md) |
| [TASK-S-16g1](TASK-S-16g1.md) | 8 класс: алгебра/геометрия/вероятность, ≥32 урока | контент-агент | ✅ Выполнена (worktree ai-ruschool-content) | [S-16g1-2026-12-02.md](../sprint-reports/S-16g1-2026-12-02.md) |
| [TASK-S-16g2](TASK-S-16g2.md) | 9 класс: алгебра/геометрия/вероятность, ≥33 урока | контент-агент | ✅ Выполнена (worktree ai-ruschool-content) | [S-16g2-2026-12-02.md](../sprint-reports/S-16g2-2026-12-02.md) |
| [TASK-S-16h](TASK-S-16h.md) | Линт уникальности `matching` (KI-023) | BackEnd | ✅ Выполнена (основной worktree) | [S-16h-2026-12-02.md](../sprint-reports/S-16h-2026-12-02.md) |
| [TASK-S-16j](TASK-S-16j.md) | Уникальные правые значения в 16 legacy `matching` (KI-026) | контент-агент | ✅ Выполнена (worktree ai-ruschool-content) | [S-16j-2026-12-02.md](../sprint-reports/S-16j-2026-12-02.md) |
| [TASK-S-16g3](TASK-S-16g3.md) | 10 класс: алгебра и начала анализа/геометрия/вероятность, ≥33 урока | контент-агент | ✅ Выполнена (worktree ai-ruschool-content) | [S-16g3-2026-12-03.md](../sprint-reports/S-16g3-2026-12-03.md) |
| [TASK-S-16g4](TASK-S-16g4.md) | 11 класс: алгебра и начала анализа/геометрия/вероятность, ≥33 урока | контент-агент | ✅ Выполнена (worktree ai-ruschool-content) | [S-16g4-2026-12-03.md](../sprint-reports/S-16g4-2026-12-03.md) |
| [TASK-S-16i-b](TASK-S-16i-b.md) | figure `polygon`/`circle`: schema v1.3 + валидатор (KI-024) | BackEnd | ⬜ Готова к старту (worktree ai-ruschool-be) | — |
| [TASK-S-16i-u](TASK-S-16i-u.md) | figure `polygon`/`circle`: рендер SVG (KI-024) | UI | ✅ Выполнена (worktree ai-ruschool-ui) | [S-16i-u-2026-12-03.md](../sprint-reports/S-16i-u-2026-12-03.md) |
| [TASK-S-16i-k](TASK-S-16i-k.md) | 8 класс: юнит «Окружность» + перевод геометрии на polygon/circle (KI-025) | контент-агент | ✅ Выполнена (worktree ai-ruschool-content) | [S-16i-k-2026-12-03.md](../sprint-reports/S-16i-k-2026-12-03.md) |
| [TASK-S-17a-c](TASK-S-17a-c.md) | text-чекер русского: нормализация, лимиты, линты (ADR-013) | BackEnd | ✅ Выполнена (worktree ai-ruschool-be) | [S-17a-c-2026-12-03.md](../sprint-reports/S-17a-c-2026-12-03.md) |
| [TASK-S-17a-k](TASK-S-17a-k.md) | Русский 1–4: 30 уроков (Канакина/Горецкий) | контент-агент | ✅ Выполнена (worktree ai-ruschool-content) | [S-17a-k-2026-12-03.md](../sprint-reports/S-17a-k-2026-12-03.md) |
| [TASK-S-17u](TASK-S-17u.md) | Бренд ai-brand: M3-токены, логотип, типографика, тёмная тема | UI | ✅ Выполнена (worktree ai-ruschool-ui) | [S-17u-2026-12-03.md](../sprint-reports/S-17u-2026-12-03.md) |
| [TASK-S-17b](TASK-S-17b.md) | Русский 5–9: 35 уроков (Ладыженская, база) | контент-агент | ✅ Выполнена (worktree ai-ruschool-content) | [S-17b-2026-12-03.md](../sprint-reports/S-17b-2026-12-03.md) |
| [TASK-S-17c](TASK-S-17c.md) | Русский 10–11: 20 уроков (Гольцова, база) | контент-агент | ✅ Выполнена (worktree ai-ruschool-content) | [S-17c-2026-12-03.md](../sprint-reports/S-17c-2026-12-03.md) |
| [TASK-S-17t](TASK-S-17t.md) | Кабинет учителя 2.0: табы, таблицы, очередь ревью | UI | ✅ Выполнена (worktree ai-ruschool-ui) | [S-17t-2026-12-03.md](../sprint-reports/S-17t-2026-12-03.md) |
| [TASK-S-17s](TASK-S-17s.md) | Экран прогресса ученика + мобильная навигация | UI | ✅ Выполнена (worktree ai-ruschool-ui) | [S-17s-2026-12-03.md](../sprint-reports/S-17s-2026-12-03.md) |
| [TASK-S-18](TASK-S-18.md) | Литература 5-11: 35 уроков (Коровина; 10-11 Лебедев) | контент-агент | ✅ Выполнена (worktree ai-ruschool-content) | [S-18-2026-12-03.md](../sprint-reports/S-18-2026-12-03.md) |
| [TASK-S-17f](TASK-S-17f.md) | UI-долг: фильтр прогресса для литературы + порог «освоено» | UI | ✅ Выполнена (worktree ai-ruschool-ui) | [S-17f-2026-12-03.md](../sprint-reports/S-17f-2026-12-03.md) |
| [TASK-S-19a](TASK-S-19a.md) | Админка-API + LLM-провайдеры (ADR-014) | BackEnd | ✅ Выполнена (worktree ai-ruschool-be) | [S-19a-2026-12-03.md](../sprint-reports/S-19a-2026-12-03.md) |
| [TASK-S-19b](TASK-S-19b.md) | UI-админка: пользователи/классы/провайдеры/квоты/аудит | UI | ✅ Выполнена (worktree ai-ruschool-ui) | [S-19b-2026-12-04.md](../sprint-reports/S-19b-2026-12-04.md) |
| [TASK-S-20a](TASK-S-20a.md) | Ядро LLM-шлюза: адаптеры, роутер, fallback, circuit, квоты | BackEnd | ✅ Выполнена (worktree ai-ruschool-be) | [S-20a-2026-12-04.md](../sprint-reports/S-20a-2026-12-04.md) |
| [TASK-S-20b](TASK-S-20b.md) | `/ai/hint` — сократическая подсказка + guardrails | BackEnd | ✅ Выполнена (worktree ai-ruschool-be) | [S-20b-2026-12-04.md](../sprint-reports/S-20b-2026-12-04.md) |
| [TASK-S-21a](TASK-S-21a.md) | `/ai/review-assist` — AI-учитель, флаги античита (без автовердикта) | BackEnd | ✅ Выполнена (worktree ai-ruschool-be) | [S-21a-2026-12-04.md](../sprint-reports/S-21a-2026-12-04.md) |
| [TASK-S-21b](TASK-S-21b.md) | UI: AI-анализ и флаги античита в кабинете учителя | UI | ✅ Выполнена (worktree ai-ruschool-ui) | [S-21b-2026-12-04.md](../sprint-reports/S-21b-2026-12-04.md) |
| [TASK-S-22a](TASK-S-22a.md) | Уровневые курсы base/advanced (ADR-015) | BackEnd | ✅ Выполнена (worktree ai-ruschool-be) | [S-22a-2026-12-04.md](../sprint-reports/S-22a-2026-12-04.md) |
| [TASK-M2](TASK-M2.md) | Пилот углублённой алгебры 7: adv-7-proof (5 уроков) | контент-агент | ✅ Выполнена (worktree ai-ruschool-content) | [M2-2026-12-04.md](../sprint-reports/M2-2026-12-04.md) |
| [TASK-S-22b](TASK-S-22b.md) | PII-маскирование LLM + FinOps-точность (KI-011) | BackEnd | ⬜ Готова к старту (worktree ai-ruschool-be) | — |
| [TASK-S-22c](TASK-S-22c.md) | UI: бейдж «углублённый» и фильтр уровня в каталоге | UI | ✅ Выполнена (worktree ai-ruschool-ui) | [S-22c-2026-12-04.md](../sprint-reports/S-22c-2026-12-04.md) |
| [TASK-M3](TASK-M3.md) | Углублённая геометрия 7: adv-7-geometry (8 уроков) + рубрика доказательств | методист | ✅ Выполнена (worktree ai-ruschool-content) | [M3-2026-12-04.md](../sprint-reports/M3-2026-12-04.md) |
| [TASK-M4](TASK-M4.md) | Advanced 8: `adv-8-algebra` (10) + `adv-8-geometry` (8) | контент-агент | ✅ Выполнена (worktree ai-ruschool-content) | [M4-2026-12-07.md](../sprint-reports/M4-2026-12-07.md) |
| [TASK-M5](TASK-M5.md) | Advanced 9: `adv-9-algebra` (8) + `adv-9-geometry` (8) | контент-агент | ✅ Выполнена (worktree ai-ruschool-content) | [M5-2026-12-07.md](../sprint-reports/M5-2026-12-07.md) |
| [TASK-M6](TASK-M6.md) | Петерсон 1 класс (24 урока) | контент-агент | ✅ Выполнена (worktree ai-ruschool-content) | [M6-2026-12-07.md](../sprint-reports/M6-2026-12-07.md) |
| [TASK-M7](TASK-M7.md) | Петерсон 2 класс (24 урока) | контент-агент | ✅ Выполнена (worktree ai-ruschool-content) | [M7-2026-12-07.md](../sprint-reports/M7-2026-12-07.md) |
| [TASK-M8](TASK-M8.md) | Петерсон 3 класс (24 урока) | контент-агент | ✅ Выполнена (worktree ai-ruschool-content) | [M8-2026-12-07.md](../sprint-reports/M8-2026-12-07.md) |
| [TASK-M9](TASK-M9.md) | Петерсон 4 класс (24 урока) | контент-агент | ✅ Выполнена (worktree ai-ruschool-content) | [M9-2026-12-07.md](../sprint-reports/M9-2026-12-07.md) |
| [TASK-M10](TASK-M10.md) | Advanced 5 (Дорофеев/Петерсон), 26 уроков | контент-агент | ✅ Выполнена (worktree ai-ruschool-content) | [M10-2026-12-07.md](../sprint-reports/M10-2026-12-07.md) |
| [TASK-S-24a](TASK-S-24a.md) | География 5 класс: 20 уроков (4 юнита) | контент-агент | ✅ Выполнена (worktree ai-ruschool-content) | [S-24a-2026-12-08.md](../sprint-reports/S-24a-2026-12-08.md) |
| [TASK-S-24b](TASK-S-24b.md) | География 6 класс: 20 уроков (4 юнита) | контент-агент | ✅ Выполнена (worktree ai-ruschool-meta) | [S-24b-2026-12-08.md](../sprint-reports/S-24b-2026-12-08.md) |
| [TASK-S-25](TASK-S-25.md) | Песочница исполнения кода (ADR-016): runner, `/sandbox/run` | BackEnd/Infra | ✅ Выполнена (worktree ai-ruschool-be) | [S-25-2026-12-08.md](../sprint-reports/S-25-2026-12-08.md) |
| [TASK-S-26](TASK-S-26.md) | Тип задания `code`: серверная проверка через песочницу | BackEnd | ✅ Выполнена (worktree ai-ruschool-be) | [S-26-2026-12-09.md](../sprint-reports/S-26-2026-12-09.md) |
| [TASK-S-27](TASK-S-27.md) | UI: редактор кода для заданий `code` | UI | ⬜ Готова к старту (worktree ai-ruschool-ui) | — |
| [TASK-S-24c](TASK-S-24c.md) | География 7 класс: 25 уроков (5 юнитов) | контент-агент | ✅ Выполнена (worktree ai-ruschool-content) | [S-24c-2026-12-08.md](../sprint-reports/S-24c-2026-12-08.md) |
| [TASK-S-24d](TASK-S-24d.md) | География 8 класс: 25 уроков (5 юнитов) | контент-агент | ✅ Выполнена (worktree ai-ruschool-content) | [S-24d-2026-12-09.md](../sprint-reports/S-24d-2026-12-09.md) |
| [TASK-S-24e](TASK-S-24e.md) | География 9 класс: 25 уроков (5 юнитов) | контент-агент | ✅ Выполнена (worktree ai-ruschool-content) | [S-24e-2026-12-09.md](../sprint-reports/S-24e-2026-12-09.md) |
| [TASK-M11](TASK-M11.md) | Advanced 6 (Дорофеев/Петерсон), 26 уроков | контент-агент | ✅ Выполнена (worktree ai-ruschool-content) | [M11-2026-12-07.md](../sprint-reports/M11-2026-12-07.md) |
| [TASK-S-23d](TASK-S-23d.md) | Ускорение тестов (KI-029): цель <10 мин | BackEnd | ⬜ Готова к старту | — |
| [TASK-M12](TASK-M12.md) | Advanced 10 (профиль/Физтех), 30 уроков | контент-агент | ✅ Выполнена (worktree ai-ruschool-content) | [M12-2026-12-07.md](../sprint-reports/M12-2026-12-07.md) |
| [TASK-M13](TASK-M13.md) | Advanced 11 (Физтех/вертикаль), 30 уроков | контент-агент | ✅ Выполнена (worktree ai-ruschool-content) | [M13-2026-12-08.md](../sprint-reports/M13-2026-12-08.md) |
| [TASK-M14](TASK-M14.md) | Сверка изданий/страниц ФПУ (KI-017) | методист | ✅ Выполнена (worktree ai-ruschool-meta) | [M14-2026-12-07.md](../sprint-reports/M14-2026-12-07.md) |
| [TASK-M15](TASK-M15.md) | Advanced 7: functions (6) + data (4) | контент-агент | ✅ Выполнена (worktree ai-ruschool-content) | [M15-2026-12-08.md](../sprint-reports/M15-2026-12-08.md) |
| [TASK-M16](TASK-M16.md) | Advanced 8: functions (6) + data (4) | контент-агент | ✅ Выполнена (worktree ai-ruschool-content) | [M16-2026-12-08.md](../sprint-reports/M16-2026-12-08.md) |
| [TASK-M17](TASK-M17.md) | Advanced 9: functions (6) + probability (6) | контент-агент | ✅ Выполнена (worktree ai-ruschool-content) | [M17-2026-12-08.md](../sprint-reports/M17-2026-12-08.md) |
| [TASK-S-23a](TASK-S-23a.md) | Self-hosted шрифты (KI-028) | UI | ✅ Выполнена (worktree ai-ruschool-ui) | [S-23a-2026-12-07.md](../sprint-reports/S-23a-2026-12-07.md) |
| [TASK-S-23b](TASK-S-23b.md) | Роль `auditor` (read-only аудит) | BackEnd | ⬜ Готова к старту (worktree ai-ruschool-be) | — |
| [TASK-S-23c](TASK-S-23c.md) | Диагностика локального `ci.ps1` (флака 543) | BackEnd/Infra | ✅ Выполнено (S-23c) | — |
| [TASK-M1](TASK-M1.md) | Методист: концепция и план углублённых курсов | методист | ✅ Выполнена (worktree ai-ruschool-content) | [M1-2026-12-04.md](../sprint-reports/M1-2026-12-04.md) |


