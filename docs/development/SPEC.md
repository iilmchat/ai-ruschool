# SPEC.md — контракты ai-ruschool

**Версия:** 0.0.0 (S-00, эскиз)
**Статус:** живой реестр контрактов. Полный DDL и OpenAPI появляются по спринтам;
до S-01 этот файл — источник истины по формам API/DTO и схеме контента.
**Связанные документы:** [ARCHITECTURE.md](ARCHITECTURE.md) · [../CONTENT_MODEL.md](../CONTENT_MODEL.md) · [../../content/schema/lesson.v1.schema.json](../../content/schema/lesson.v1.schema.json)

---

## § 1. Общие соглашения API

- База: `/api/v1`. Формат ответа: `{ "success": bool, "data": ..., "message": str|null }`.
- Ошибки: 400 (валидация), 401 (нет/просрочен access), 403 (RBAC/BOLA),
  404, 409 (конфликт), 413 (файл слишком большой), 422 (семантика), 429 (rate-limit).
  Тело — тот же конверт, `data.code` — машиночитаемый код: `validation_error`,
  `invalid_credentials`, `email_taken`, `unauthorized`, `refresh_invalid`,
  `forbidden`, `class_not_found`, `not_found`, `assignment_not_found`,
  `attempt_not_found`, `lesson_not_published`, `consent_required`,
  `file_too_large`, `rate_limited` (утверждено Lead 2026-12-01; KI-016 закрыт
  в S-05, 429-код добавлен в S-11b).
- Auth: `Authorization: Bearer <access>` (15 мин); refresh — HttpOnly-cookie
  `refresh_token` (30 дн, ротация, reuse-detection). Access-токен на клиенте —
  только в памяти (не в localStorage); запросы с `credentials: "include"`.
- Пагинация: `?limit=&offset=` → `data: { items, total, limit, offset }`.
- Даты: ISO 8601 UTC (`...Z`). Id: UUID.
- Служебные: `GET /healthz` → `{status, db, redis}`;
  `GET /api/v1/readyz` → `{status, migrationsUpToDate}`.

## § 2. Эндпоинты MVP v0.1.0 (эскиз)

### Auth и профиль
| Метод | Путь | Роли | Назначение |
| :--- | :--- | :--- | :--- |
| POST | `/auth/register` | public | учитель/родитель/админ (email + пароль) |
| POST | `/auth/login` | public | логин; ученик: `{inviteCode, login, password}` (без email, ADR-005; утверждено Lead 2026-12-01) |
| POST | `/auth/refresh` | cookie | ротация refresh |
| POST | `/auth/logout` | any | отзыв refresh |
| GET | `/auth/me` | any | профиль + роль + age_group (S-04: путь сгруппирован под `/auth`) |

Refresh (S-09): `POST /auth/refresh` возвращает `TokenOut` `{accessToken, tokenType}`
**без пользователя**; профиль клиент получает отдельно — `GET /auth/me`.

### Классы
| Метод | Путь | Роли | Назначение |
| :--- | :--- | :--- | :--- |
| POST | `/classes` | teacher | создать класс (grade, name) → invite_code |
| POST | `/classes/join` | student | вход по инвайт-коду |
| GET | `/classes` | any auth | свои классы (teacher: owner; student: member) |
| GET | `/classes/{id}/members` | teacher(owner) | список учеников |
| GET | `/classes/{id}/dashboard` | teacher(owner) | прогресс/флаги класса |
| POST | `/classes/{id}/invite` | teacher(owner) | перевыпуск инвайт-кода (S-04) |

Форма класса (S-04/S-09): `{id, name, grade, schoolYear, ownerTeacherId,
inviteCode, memberCount, createdAt}`; список — `{items, total}`; `inviteCode`
возвращается `null` для не-владельца. `POST /classes` — только teacher (иначе 403),
`name` 2–60, `grade` 1–11.

### Контент и уроки
| Метод | Путь | Роли | Назначение |
| :--- | :--- | :--- | :--- |
| GET | `/courses?subject=&grade=` | any | каталог курсов |
| GET | `/lessons/{id}` | any | урок (theory + exercises без ответов) |
| POST | `/lessons/{id}/check` | student | stateless-проверка одного ответа (вердикт engine) |

Урок (S-09): `{id, slug, title, status, schemaVersion, content}`; `content` без
`check`/`solutionSteps`; набор для classwork — `exercises`, для homework —
`homework` (в lesson-01 `manual_review` есть только в homework).

### Задания и попытки
| Метод | Путь | Роли | Назначение |
| :--- | :--- | :--- | :--- |
| POST | `/assignments` | teacher | назначить урок классу (classwork/homework, due_at) |
| GET | `/assignments/my` | student | мои задания |
| POST | `/attempts` | student | начать попытку (lesson_id, assignment_id?) |
| POST | `/attempts/{id}/answers` | student(owner) | отправить ответ(ы) → вердикты |
| POST | `/attempts/{id}/finish` | student(owner) | завершить → score |
| GET | `/attempts/{id}` | owner/teacher | результат попытки |

Форма результата попытки (S-09, утверждено Lead):
`{id, lessonId, status, startedAt, finishedAt, score, maxScore, answers:
[{exerciseId, verdict, score, maxScore, hintsUsed, solutionSteps}]}`.
`maxScore` — сумма максимумов **отвеченных** заданий; `solutionSteps` и
`correctAnswer` — только в результате завершённой попытки.

### Загрузка решений
| Метод | Путь | Роли | Назначение |
| :--- | :--- | :--- | :--- |
| POST | `/submissions` | student | multipart: file + attempt_id?/exercise_id? |
| GET | `/submissions/{id}` | owner/teacher | метаданные + подписанная ссылка |
| GET | `/submissions?status=uploaded` | teacher | очередь ревью |
| POST | `/submissions/{id}/review` | teacher | вердикт + комментарий |

Загрузка (S-06/S-09): multipart `file` (jpeg/png/webp/pdf, ≤ 10 МБ), опционально
`attemptId`/`exerciseId`; лимит — 3 загрузки на пару (attempt, exercise);
`GET /submissions/{id}` возвращает `signedUrl` + `expiresIn` (TTL 300 с);
review: `{verdict: accepted|rejected, comment}`, повторное ревью разрешено (аудит);
`accepted` → points, `rejected` → 0.

### Прогресс и согласие
| Метод | Путь | Роли | Назначение |
| :--- | :--- | :--- | :--- |
| GET | `/progress/my` | student | мастерство по урокам (EMA) |
| GET | `/progress/student/{id}` | teacher/parent(link) | прогресс ученика |
| POST | `/consents` | parent | согласие на обработку (scope) |
| POST | `/consents/revoke` | parent | отзыв согласия (S-04) |
| GET | `/consents/status?student_id=` | teacher/parent | статус согласий |

## § 3. DTO проверки (engine)

```jsonc
// AnswerPayload — зависит от типа задания
{ "exerciseId": "ex-01", "type": "numeric_input", "value": "5" }
{ "exerciseId": "ex-02", "type": "single_choice", "selectedIndex": 2 }
{ "exerciseId": "ex-03", "type": "ordering", "order": ["1","3","5","8"] }
{ "exerciseId": "ex-04", "type": "matching", "pairs": [["2+3","5"],["4+4","8"]] }
{ "exerciseId": "ex-05", "type": "numeric_input", "value": "5", "hintsUsed": 1 }

// /check — stateless: attemptId НЕ принимается (422, S-09).
// Вердикты внутри попытки фиксируются батчем POST /attempts/{id}/answers.
// hintsUsed — camelCase в API (в engine параметр hints_used); −25% за подсказку.

// Verdict — ответ engine
{
  "verdict": "correct" | "incorrect" | "partial" | "manual_review",
  "score": 1.0,            // 0..points, с учётом hints_used
  "maxScore": 1,
  "feedback": "Верно!",    // RU, без раскрытия правильного ответа при incorrect
  "correctAnswer": null     // в /check ВСЕГДА null; раскрытие — только в результате
                            // попытки после finish (политика S-05)
}
```

## § 3.2. Политики оценивания и чекеров (зафиксировано S-03)

- **Балл:** `score = points × доля_верных − 25% × hints_used`, не ниже 0.
- **choice_set:** дубликаты индексов дедуплицируются; частичный балл =
  (верные выбранные − ошибочные выбранные) / всего верных, не ниже 0.
- **ordering / matching:** частичный балл пропорционален верным позициям / парам.
- **text:** нормализация `lower_trim` + схлопывание Unicode-пробелов;
  ё/е эквивалентны для предмета `russian` (политика предмета).
- **manual_review:** вердикт `manual_review`, без автооценки; решение за учителем
  (загрузка решения, ADR-006).
- **expression (CAS):** до S-15 engine возвращает `UnsupportedCheckKindError`
  (явная ошибка конфигурации, не тихий incorrect) — KI-005.
- **Ошибки конфигурации задания** (`InvalidExerciseError`, `UnsupportedCheckKindError`)
  отличаются от ошибок ответа ученика: мусор/пустота → `incorrect`, не exception.
- **Повторная проверка** задания перезаписывает вердикт; итог попытки — сумма
  последних вердиктов по заданиям (S-08; семантику повторных попыток уточняет S-05).

## § 3.1. Golden-кейсы engine (обязательный минимум для S-03)

Каждый чекер покрывается таблицей «вход → вердикт». Ниже — эталонные кейсы;
BackEnd расширяет, но не удаляет. Engine — чистая функция (ADR-003).

**numeric** (`{kind:"numeric", value, tolerance?}`):
| Ответ ученика | Ожидание |
| :--- | :--- |
| `"5"` при value=5 | correct |
| `"5,0"` / `"5.0"` при value=5 | correct (нормализация запятой/точки) |
| `" 5 "` при value=5 | correct (trim) |
| `"6"` при value=5 | incorrect |
| `"5.01"` при value=5, tolerance=0.01 | correct |
| `"abc"`, `""`, `"1/2"` | incorrect (не exception) |
| `"-3"` при value=-3 | correct |

**fraction** (`{kind:"fraction", numerator, denominator, requireSimplified?}`):
| Ответ | Ожидание |
| :--- | :--- |
| 2/4 при 1/2, requireSimplified=false | correct (эквивалентность) |
| 2/4 при 1/2, requireSimplified=true | incorrect |
| 1/2 при 1/2 | correct |
| знаменатель 0 | incorrect (невалидный ответ, не exception) |

**choice / choice_set**:
| Ответ | Ожидание |
| :--- | :--- |
| selectedIndex = correctIndex | correct |
| selectedIndex ≠ correctIndex | incorrect |
| choice_set: все верные индексы | correct |
| choice_set: часть верных | partial (балл пропорционален) |
| choice_set: дубликаты индексов | incorrect / нормализация (зафиксировать политику) |

**ordering / matching**:
| Ответ | Ожидание |
| :--- | :--- |
| полный верный порядок / все пары | correct |
| часть верных позиций / пар | partial (пропорционально) |
| пустой ответ | incorrect |

**text** (`{kind:"text", accepted[], normalize}`):
| Ответ | Ожидание |
| :--- | :--- |
| точное совпадение с accepted | correct |
| иной регистр / лишние пробелы (lower_trim) | correct |
| ё/е — по политике предмета (зафиксировать) | согласно политике |
| не из accepted | incorrect |

**Общие правила:** не-число/мусор → `incorrect`, никогда exception; случайность
запрещена; `hints_used` снижает балл (−25% за подсказку, не ниже 0); вердикт
`partial` только для choice_set/ordering/matching.

## § 4. Схема контента lesson.v1

Источник: [`content/schema/lesson.v1.schema.json`](../../content/schema/lesson.v1.schema.json)
(JSON Schema 2020-12). Описание полей и конвейер — [../CONTENT_MODEL.md](../CONTENT_MODEL.md).
Pydantic-модели в `backend/domains/content/models.py` обязаны соответствовать схеме
(тест-синхронизация schema ↔ pydantic).

## § 5. DDL (эскиз ключевых таблиц)

Полный DDL — Alembic-миграции по спринтам (S-04…). Ключевое:

- `users(id UUID PK, role TEXT CHECK, display_name TEXT, email TEXT NULL UNIQUE,
  login TEXT NULL UNIQUE (ученик, S-04), password_hash TEXT, age_group TEXT,
  created_at TIMESTAMPTZ)`
- `classes(id UUID PK, owner_teacher_id UUID FK users, grade INT CHECK 1..11,
  name TEXT, invite_code TEXT UNIQUE, school_year TEXT)`
- `class_members(class_id FK, student_id FK, PRIMARY KEY(class_id, student_id))`
- `lessons(id UUID PK, unit_id FK, slug TEXT, content_json JSONB,
  schema_version INT, status TEXT CHECK draft/review/published)`
- `attempts(id UUID PK, student_id FK, lesson_id FK, assignment_id FK NULL,
  score NUMERIC, status TEXT, started_at, finished_at)`
- `answers(attempt_id FK, exercise_id TEXT, payload JSONB, verdict TEXT,
  score NUMERIC, hints_used INT, PRIMARY KEY(attempt_id, exercise_id))`
- `submissions(id UUID PK, student_id FK, file_key TEXT UNIQUE, mime TEXT,
  size_bytes INT, status TEXT, teacher_comment TEXT NULL)`
- RLS: `class_members`-политики на выборки учеников/попыток (ADR-004).

## § 6. Реестр изменений контрактов

| Дата | Спринт | Изменение |
| :--- | :--- | :--- |
| 2026-11-30 | S-00 | создан эскиз контрактов MVP |
| 2026-11-30 | S-02 | pydantic-модели lesson.v1 синхронизированы с JSON Schema: тест контрактов, пример и негативные кейсы прогоняются обоими валидаторами (KI-008 Fixed) |
| 2026-11-30 | S-03 | engine `check(exercise, answer, hints_used) -> Verdict`; `POST /lessons/{id}/check`; вердикт `manual_review` для типа manual (автооценки нет); политики оценивания и чекеров закреплены в § 3.2 (Lead) |
| 2026-12-01 | S-07 | утверждены контракты UI: payload student-login `{inviteCode, login, password}`, `GET /classes`, форма класса, коды ошибок `data.code` (Lead) |
| 2026-12-01 | S-08 | контракты плеера: `attemptId` в `/check`, `hintsUsed`, форма `AttemptResult`, публичный DTO урока без `check`/`solutionSteps` (Lead) |
| 2026-12-01 | S-09 | фактические контракты: `/auth/me` + refresh без пользователя; `/check` stateless (`attemptId` → 422); `AttemptOut.answers[]`; класс `{schoolYear, ownerTeacherId}`, список `{items,total}`; урок `{slug, status, content}`; submissions `signedUrl` TTL 300 (Lead) |
| 2026-11-30 | этап G | добавлен § 7: эскиз ИИ-контура и админки (S-27…S-30) |
| 2026-12-01 | S-04 | контракт auth/классов/согласий: ученик регистрируется/входит по `login` + `inviteCode` (без email), staff/parent — по email; `users.login` — nullable UNIQUE; `GET /auth/me` (в § 2 — `/me`); `POST /classes/{id}/invite` — перевыпуск кода; `GET /classes/{id}/dashboard`, `POST /consents/revoke`; `GET /lessons/{id}` отдаёт урок без `check`/`solutionSteps`; ошибки BOLA — 403, чужой/неопубликованный урок — 404 |
| 2026-12-01 | S-05 | API курсов/назначений/попыток/прогресса: `GET /courses`, `GET /courses/{id}`, `POST /assignments`, `GET /assignments/my`, `GET /classes/{id}/assignments`, `POST /attempts`, `POST /attempts/{id}/answers` (батч), `POST /attempts/{id}/finish`, `GET /attempts/{id}`, `GET /progress/my`, `GET /progress/student/{id}`, `GET /classes`; `lessons.slug` = стабильный id урока (KI-013 Fixed); ошибки несут `data.code` (KI-016 Fixed) с новыми кодами `assignment_not_found`, `attempt_not_found`, `lesson_not_published`, `consent_required`; `correctAnswer`/`solutionSteps` раскрываются только в `finish`/`GET /attempts/{id}` после завершения |
| 2026-12-01 | S-06 | API загрузок решений: `POST /submissions` (multipart `file` + optional `attemptId`/`exerciseId`; JPEG/PNG/WebP/PDF ≤ 10 МБ, не более 3 на задание), `GET /submissions?status=&limit=&offset=` (очередь учителя класса/admin), `GET /submissions/{id}` (owner/teacher/admin + `signedUrl`/`expiresIn`), `POST /submissions/{id}/review` (`{verdict: accepted\\|rejected, comment}`); accepted засчитывает баллы `manual_review`, rejected — 0; новые коды `invalid_file_type`, `file_too_large`, `submission_limit_reached`, `submission_not_found`, `storage_error` |
| 2026-12-01 | S-15b | CAS-чекер `expression`: `{kind:"expression", equivalentTo, variables?}`; ответ — строка выражения, charset `[0-9a-zA-Z_+\-*/^(). ]`, длина ≤ 256, запрет `__`/`lambda`/`import`/`eval`/`exec`; `variables` ≤ 6, только объявленные символы; функции `sqrt/abs/sin/cos/tan/log/exp/pi/e`; эквивалентность — `simplify` + детерминированные точки (0, 1, −1, 2, ½, 3) с tolerance 1e-9, политика «эквивалентно на области определения» (`x/x ≡ 1`); невалидный ответ → incorrect, ошибка конфигурации → `InvalidExerciseError`. Линты валидатора: чётность неэкранированных `$` во всех текстовых полях; figure `alt`/`desc`, charset `expr`, `domain` из 2 чисел, ≤50 точек, непустой `data` для bar_chart/histogram (KI-005 частично Fixed, KI-020 Fixed). Предложение Lead: перенести текст в § 3/§ 3.2 |
| 2026-12-03 | S-16i-b | JSON Schema figure v1.3 (аддитивно, `schemaVersion` остаётся 1): `kind` += `polygon`/`circle`; `polygon` — `vertices` (≥3 пар `[x,y]`), `labels` (длина = числу вершин), `marks` по конвенции S-16d, `closed` (default true); `circle` — `center` `[x,y]`, `radius` > 0, `arc` `{startDeg,endDeg}` (0 ≤ start < end ≤ 360), `points` внутри/на окружности (tolerance 1e-6), `labels`. Pydantic `Figure`/`FigureArc` и линты валидатора синхронны со схемой; старые фигуры валидны (405/405 уроков). Рендер SVG — UI-трек S-16i-u; KI-024 Fixed (BackEnd, частично). Предложение Lead: перенести в § 2.2/§ 4 CONTENT_MODEL |
| 2026-12-03 | S-17a-c | `text`-чекер (ADR-013): `{kind:"text", accepted[], normalize}`; `normalize` ∈ `{None, "lower_trim", "lower_trim_strip_punct"}` (default lower_trim); NFC → схлопывание пробелов → trim → lower; `lower_trim_strip_punct` удаляет `.,!?;:—–«»"()`, сохраняя дефис и мягкий знак; для `subject: russian` ё ≡ е; ответ > 300 символов / пустой / нестроковый → incorrect; `accepted` 1–20 непустых, иначе `InvalidExerciseError`. Линты: accepted без краевых/двойных пробелов, уникальность после нормализации с учётом предмета, поддерживаемые normalize. Предложение Lead: перенести в § 3.2 |
| 2026-12-03 | S-19a | Админ-API (ADR-014): `GET /admin/users?role=&q=&limit=&offset=`, `PATCH /admin/users/{id}` `{role?, isActive?}` (self-protection → 403 `self_protection`), `GET /admin/classes` (агрегаты без ПДн), `GET/POST/PUT/DELETE /admin/providers` (ключ write-only, маска `sk-***last4`, `POST/PUT` с `apiKey`), `GET /admin/quotas`, `PUT /admin/quotas/{id}` (переопределение лимитов), `GET /admin/audit?action=&actorId=&limit=&offset=`. Коды: `user_not_found`, `provider_not_found`, `invalid_provider_kind`, `invalid_provider_url`, `self_protection`; rate-limit 429 `rate_limited`. Ключи Fernet (`LLM_KEK`), в prod без ключа старт запрещён; аудит `admin.user.updated`, `admin.provider.created/updated`, `admin.provider.key_rotated`, `admin.quota.updated`. Предложение Lead: перенести в § 7 |
| 2026-12-04 | S-20a | Ядро LLM-шлюза (ADR-010): `LLMMessage{role,content}`, `LLMRequest{messages,task∈hint|review|default,maxTokens,temperature}`, `LLMResponse{text,provider,model,tokensIn,tokensOut,costRub,latencyMs}`; адаптеры `openai_compat` (`POST {baseUrl}/chat/completions`), `yandexgpt` (`/foundationModels/v1/completion`, `folder_id`/auth_type в `extra`), `gigachat` (OAuth `/api/v2/oauth` + `/api/v2/chat/completions`, кэш токена); ретраи только timeout/5xx (2), circuit breaker Redis (`LLM_CIRCUIT_*`), fallback по priority и task-фильтру, квоты `llm_usage` vs `monthly_*`/`LLM_MONTHLY_*` → hard-stop; usage после успеха; ошибки `ProviderTimeout`, `ProviderHTTPError`, `ProviderAuthError`, `QuotaExceeded`, `NoProviderAvailable`; ключи расшифровываются только на вызов, не логируются. Предложение Lead: перенести в § 7/ADR-010 |
| 2026-12-04 | S-20b | `POST /api/v1/ai/hint` (student, owner attempt): `{attemptId, exerciseId, question?≤500}` → `{hint, hintsUsed, provider}`; BOLA/consent/status in_progress; system-политика ADR-011 (без готового ответа/решения, ≤2 предложений/300 символов, русский); task=hint, maxTokens≤200; ответ 503 `ai_unavailable` при `NoProviderAvailable`/`QuotaExceeded`; пост-фильтр engine `correctAnswer`/`solutionSteps` (text_norm/numeric) → безопасный шаблон + `ai.hint.blocked`; hintsUsed +1 (cap 3, если строка ответа есть); rate-limit 10/мин student, 20/мин attempt (429 `rate_limited`); аудит `ai.hint.issued` без текстов. Предложение Lead: перенести в § 7 |
| 2026-12-04 | S-21a | `POST /api/v1/ai/review-assist` (teacher/admin, teacher — свой класс): `{submissionId, force?}` → `{analysis≤500, flags:[{code,confidence?}], confidence 0..1, provider}`; изображение не отправляется (только prompt/метаданные/история, OCR — S-22); флаги только `low_effort`, `plagiarism_suspected`, `ai_assistance_suspected` (только от провайдера), `profile_mismatch`; reviewed без force → 409 `submission_not_ready`; 503 `ai_unavailable` при недоступном шлюзе/таймауте; rate-limit 20/мин teacher (429 `rate_limited`); аудит `ai.review.assisted` без текста анализа/работы; вердикт не меняется. Предложение Lead: перенести в § 7 |
| 2026-12-04 | S-22a | `lesson.v1` v1.4 (аддитивно): top-level `lesson.level ∈ {base, advanced}` (default base; `textbookRefs[].level` остаётся); `courses.level` + уникальность `(subject, grade, level)`, base id/uuid5 не меняются, advanced — отдельный курс «(углублённый)»; импорт по `(subject, grade, level)`; `GET /courses?level=base|advanced`, `CourseOut/CourseDetailOut.level`; base 530 уроков остаются base, advanced-курс появляется только при advanced-уроках. Предложение Lead: перенести поля/фильтр в § 2/§ 5 |
| 2026-12-04 | S-22b | PII-маскирование LLM-промптов (KI-011, в объёме промптов): `domains/llm/pii.py` `mask_text`/`mask_meta` — email→`[email]`, login→`[login]`, ФИО/displayName→`[name]`, телефон→`[phone]`, адрес→`[address]`, имя файла→`[file].png`; `ai/hint` маскирует вопрос/контекст, `ai/review-assist` — задание/историю и передаёт только `ext`+размер (без `original_name`); математика/ответы не меняются; FinOps: цены prompt/completion за 1K из `LlmProvider.extra` с fallback на env, `llm_usage.cost_rub` точно до 4 знаков, `GET /admin/quotas.costRub` — 2 знака, `budgetWarning` при >80 % бюджета без блокировки. Предложение Lead: перенести в § 7 |
| 2026-12-07 | S-23b | Роль `auditor` (read-only): `USER_ROLES`/`ck_users_role` += `auditor`, миграция `s23_auditor_role` без изменения существующих ролей; identity staff (email, login NULL); JWT `role=auditor`, dependency `require_auditor_or_admin`; GET `/admin/audit`, `/admin/users`, `/admin/providers`, `/admin/quotas`, `/admin/classes` → 200, все POST/PUT/PATCH/DELETE → 403 `forbidden`; `/admin/users` для auditor — только служебные поля (email/login скрыты, displayName `[name]`, `q` без ПДн); RLS: только SELECT `class_members` для memberCount, попытки/решения/согласия недоступны; чтение auditor не аудируется (решение MVP). Предложение Lead: перенести роли/матрицу в § 7 |
| 2026-12-08 | S-25 | Песочница Python (ADR-016): сервис `sandbox-runner` (`sandbox/`, non-root, read-only rootfs, tmpfs `/tmp`, `internal`-сеть без egress, без docker.sock); `POST /run {language:"python", code≤20 КБ, stdin?}` → `{stdout,stderr,exitCode,durationMs,truncated}`, RLIMIT_CPU 3 с/AS 256 МБ/NPROC 32, timeout 5 с, вывод ≤16 КБ; backend `POST /api/v1/sandbox/run` (student, владение attempt/assignment → 403) с rate-limit 10/мин, таймаутом 8 с, 503 `sandbox_unavailable`, аудитом `sandbox.run` без кода/вывода. Предложение Lead: перенести контракт/коды в § 7 |
| 2026-12-09 | S-26 | `lesson.v1` аддитивно: `type: "code"`, `check.kind: "code"` `{language:"python", tests:[{stdin?,expectedStdout}], timeoutS?}`; 1–5 тестов, stdin/expectedStdout ≤2000; `answer {code≤20 КБ}` проверяется серверно через sandbox по stdout (CRLF→LF, trailing whitespace), только `correct`/`incorrect`, timeout → incorrect, недоступность → 503 `sandbox_unavailable`; rate-limit 10/мин, BOLA по attempt; код/вывод не в логах/аудите, expectedStdout — только после finish. Предложение Lead: перенести в § 7 / обновить ADR-016 |
| 2026-12-01 | S-11b | security-hardening: API-заголовки (`X-Content-Type-Options`, `X-Frame-Options`, `Referrer-Policy`, `Permissions-Policy`, `Cross-Origin-Opener-Policy`), CSP и HSTS на prod-edge; rate-limit/lockout параметризованы `RATELIMIT_*` (дефолты S-04 без изменений); код ошибки 429 в конверте — **`rate_limited`** (предложение Lead: добавить в § 1 рядом с остальными кодами) |

## § 7. ИИ-контур и админка (эскиз, S-27…S-30)

> **Обновление (2026-12-03):** админка-API — **S-19a** по **ADR-014**; план ИИ-контура —
> [AI-CONTOUR-PLAN.md](AI-CONTOUR-PLAN.md); фактические контракты и коды ошибок
> фиксируются в § 6 по итогам S-19a.

| Метод | Путь | Роли | Назначение |
| :--- | :--- | :--- | :--- |
| POST | `/ai/hint` | student(owner attempt) | сократическая подсказка (без готового ответа), учитывает hints_used |
| POST | `/ai/review-assist` | teacher | анализ загруженного решения: ход рассуждений, флаги античита |
| POST | `/sandbox/run` | student(owner attempt/assignment) | исполнение Python-кода в изолированном runner; без кода/вывода в аудите |
| GET | `/admin/providers` | admin | список LLM-провайдеров/маршрутов |
| POST | `/admin/providers` | admin | добавить/настроить провайдера (ключ write-only) |
| GET | `/admin/quotas` | admin | квоты/бюджеты/расходы (FinOps) |
| GET | `/admin/users` | admin | пользователи/роли |
| GET | `/admin/audit` | admin/auditor | аудит (в т.ч. LLM-вызовы) |
| GET | `/admin/flags` | teacher/admin | флаги античита, решение за учителем |

Guardrails ассистента (ADR-011): ответ не содержит готового решения/ответа,
не повторяет теорию урока; промпт-политика + пост-фильтр. Флаги античита —
только сигнал, итоговое решение за учителем-человеком.

**Песочница S-25 (ADR-016):** `POST /api/v1/sandbox/run`
`{attemptId? , assignmentId?, language:"python", code≤20 КБ, stdin?}` →
`{stdout,stderr,exitCode,durationMs,truncated}`; только student и только свой
attempt/assignment (иначе 403 `forbidden`); `code`/`stdout`/`stderr` не пишутся
в логи и аудит (`sandbox.run` содержит только attemptId/assignmentId,
language, exitCode, durationMs, truncated). Runner — отдельный сервис
`sandbox-runner` (non-root, read-only rootfs, tmpfs `/tmp`, internal-сеть без
egress, без docker.sock): RLIMIT_CPU 3 с, RLIMIT_AS 256 МБ, RLIMIT_NPROC 32,
timeout 5 с, вывод ≤16 КБ. Backend: rate-limit 10/мин, таймаут 8 с,
недоступность runner → 503 `sandbox_unavailable`.

**Code-задания S-26 (ADR-016):** `lesson.v1` аддитивно добавляет
`type:"code"` и `check.kind:"code"`:
`{language:"python", tests:[{stdin?,expectedStdout}], timeoutS?}`
(1–5 тестов, stdin/expectedStdout ≤2000, timeoutS 1–5). Ответ ученика —
`{code≤20 КБ}` в рамках попытки; сервер прогоняет код в sandbox по каждому
тесту и сравнивает stdout после нормализации (CRLF→LF, trailing whitespace).
Вердикт только `correct` (все тесты) или `incorrect`; timeout/truncated →
`incorrect` с безопасным сообщением; недоступность sandbox → 503
`sandbox_unavailable`. Код/stdout/stderr не логируются и не аудируются;
`expectedStdout` раскрывается как `correctAnswer` только после finish.
`/lessons/{id}/check` для code возвращает 422 — проверка только в попытке.

**Предложение S-22b (PII/FinOps — перенести в § 7 и § 2):**
- перед внешним LLM-вызовом промпт и метаданные проходят `mask_text`/`mask_meta`
  (`email`, `login`, `displayName/ФИО`, телефон, адрес → плейсхолдеры; имя
  файла → `[file].png`); учебный текст/математика/ответы не маскируются;
  `review-assist` не отправляет `original_name` — только `ext` и размер;
- FinOps: цены за 1K prompt/completion токенов задаются в `LlmProvider.extra`
  (`inputCostPer1kRub`/`outputCostPer1kRub`) с fallback на
  `LLM_INPUT_COST_PER_1K_RUB`/`LLM_OUTPUT_COST_PER_1K_RUB`;
  `GET /admin/quotas` отдаёт `costRub` с 2 знаками и `budgetWarning=true`
  при расходе >80 % месячного бюджета (предупреждение, не блокировка).
