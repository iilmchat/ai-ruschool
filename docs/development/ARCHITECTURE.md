# Архитектура ai-ruschool

**Версия:** 0.0.0 (S-00, обновлено 2026-11-30)
**Статус:** Living document — обновляется при значимых архитектурных изменениях.
**Связанные документы:** [RULES.md](RULES.md) · [SPEC.md](SPEC.md) · [RELEASES.md](RELEASES.md) · [../CONTENT_MODEL.md](../CONTENT_MODEL.md) · [v0.1/DESIGN.md](v0.1/DESIGN.md)
**Наследие:** стек и процесс — `ai_chessclass` (v1.0.1); структура документации — `IIChatTools`.

---

## § 1. Обзор

**ai-ruschool** — платформа интерактивных школьных занятий: учебники →
структурированные уроки → классные и домашние задания → автоматическая проверка
тестами + загрузка решений школьников → прогресс и кабинет учителя.

**Ключевые идеи:**

1. **Content-as-code.** Уроки — JSON-файлы в git (`content/`), валидируются
   JSON Schema + pydantic, проходят методическое ревью. Контент отделён от кода.
2. **Сервер авторитетен.** Мгновенная обратная связь в UI — оптимистичная;
   итоговый вердикт всегда выносит детерминированный engine на сервере.
3. **Наследование проверенного.** Стек, CI-гейты, паттерны auth/classes/consent/
   progress/audit берутся из production-проекта `ai_chessclass` — не изобретаем.
4. **Приватность детей по умолчанию.** Минимум ПДн, родительское согласие,
   изоляция классов, аудит. 152-ФЗ — проектное ограничение, не «фича потом».

**Цели MVP v0.1.0:** математика, 1 класс, полный цикл «урок → классное задание →
домашнее задание → автопроверка → загрузка решения → ревью учителя → прогресс».

**Не-цели MVP:** OCR рукописных решений, адаптивная траектория, нативные
мобильные приложения, SSO/ЭЖД-интеграции, LLM-генерация контента (всё — бэклог).

---

## § 2. Стек (ADR-001)

| Слой | Технология | Обоснование |
| :--- | :--- | :--- |
| Backend | Python 3.12 + FastAPI + SQLAlchemy 2.0 (async) + Alembic | production-опыт команды (ai_chessclass), async I/O, типизация mypy |
| БД | PostgreSQL 17 (+ pgvector позже) | RLS-изоляция классов, надёжность, опыт команды |
| Очереди | Redis 7 + arq | фоновые задачи: тяжёлая проверка, будущий OCR, PDF-отчёты |
| Frontend | React 19 + TypeScript + Vite | опыт команды, быстрый dev-цикл |
| Engine проверки | чистый Python: `decimal.Decimal`, `fractions.Fraction`, sympy (7+ класс) | детерминизм, golden-тесты, без eval пользовательского ввода |
| Файлы | S3-совместимое (MinIO в dev) | решения школьников не в БД и не на диске API |
| Auth | Argon2id + JWT access (15 мин) + refresh HttpOnly-cookie (30 дн, ротация) | паттерн ai_chessclass S-47/S-90 |
| Тесты | pytest · Vitest · Playwright + axe-core | пирамида + a11y-гейт |
| Качество | ruff · mypy · pip-audit · gitleaks · doc-lint | CI-гейты ai_chessclass |
| Инфра | Docker Compose (dev/e2e/staging/prod) · GitHub Actions | весь контур в контейнерах |

---

## § 3. Структура репозитория

```text
ai-ruschool/
├── backend/                  # FastAPI-приложение (BackEnd-агент)
│   ├── app/                  # main.py, worker.py (arq), routers/
│   ├── domains/              # доменные модули (паттерн ai_chessclass):
│   │   ├── auth/             #   Argon2id, JWT, refresh-ротация, RBAC
│   │   ├── classes/          #   классы, инвайт-коды, class_members
│   │   ├── consent/          #   родительское согласие, возрастные группы
│   │   ├── content/          #   курсы/юниты/уроки, загрузка content/
│   │   ├── assignments/      #   классные/домашние назначения
│   │   ├── attempts/         #   попытки, ответы, вердикты
│   │   ├── submissions/      #   загрузка решений (S3), ревью учителя
│   │   ├── progress/         #   прогресс, дашборды, streak
│   │   ├── audit/            #   audit_logs
│   │   └── retention/        #   сроки хранения, DSAR-удаление
│   ├── engine/               # ДВИЖОК ПРОВЕРКИ (чистый, без I/O):
│   │   ├── models.py         #   Exercise/CheckSpec/Verdict (pydantic)
│   │   ├── checkers/         #   numeric, fraction, choice, ordering, matching, text
│   │   └── service.py        #   check(exercise, answer) -> Verdict
│   ├── db/                   # модели SQLAlchemy, сессии
│   ├── migrations/           # Alembic (имена sXX_<slug>)
│   ├── tests/                # pytest: engine golden, API, домены
│   ├── pyproject.toml        # зависимости + ruff + mypy
│   └── requirements.lock     # hash-lock сборка (pip-compile --generate-hashes)
├── frontend/                 # React 19 + Vite (UI-агент)
│   ├── src/
│   │   ├── app/              #   роутер, провайдеры, layout
│   │   ├── pages/            #   lesson-player, homework, teacher, profile
│   │   └── shared/           #   api-client, ui-kit, hooks, i18n (RU)
│   ├── e2e/                  # Playwright journey + axe-core
│   └── package.json
├── content/                  # КОНТЕНТ (Lead + методисты, BackEnd — схема)
│   ├── schema/lesson.v1.schema.json
│   └── math/grade-01/unit-01/lesson-01.json
├── docs/                     # документация (структура IIChatTools)
├── scripts/                  # ci.ps1, e2e.ps1, doc_lint.py, backup… (Infra)
├── deploy/                   # nginx edge, certs, prod-конфиги (Infra)
├── .github/workflows/        # ci.yml, e2e.yml, load.yml (Infra)
├── docker-compose.dev.yml    # db+redis+minio+api+worker+web
├── docker-compose.e2e.yml
└── README.md · CHANGELOG.md · .env.example
```

---

## § 4. Слои и потоки

```text
┌────────────────────────────────────────────────────────────────────┐
│  frontend (React 19 + Vite, :3210)                                 │
│  Плеер урока · Тренажёр заданий · Загрузка решений · Кабинет учителя│
└──────────────────────────▲─────────────────────────────────────────┘
                           │ REST /api/v1 (JWT access + refresh cookie)
                           ▼
┌────────────────────────────────────────────────────────────────────┐
│  backend API (FastAPI, :8040)                                      │
│  routers → domains (auth/classes/content/assignments/attempts/     │
│            submissions/progress/consent/audit)                     │
│  RBAC-guard + object-level authorization (BOLA-хелперы)            │
└───────▲──────────────────▲──────────────────────▲──────────────────┘
        │                  │                      │
        ▼                  ▼                      ▼
┌──────────────┐  ┌─────────────────┐  ┌──────────────────────────┐
│ engine       │  │ PostgreSQL 17   │  │ S3 / MinIO (:9040)       │
│ (чистый,     │  │ (:5441)         │  │ bucket ruschool-         │
│ детерминир., │  │ RLS-изоляция    │  │ submissions/{student}/…  │
│ без I/O)     │  │ классов         │  └──────────────────────────┘
└──────────────┘  └─────────────────┘
        ▲
        │ arq-задачи (тяжёлая проверка, будущий OCR, PDF-отчёты)
┌──────────────────────────────────────────────────────────────────┐
│  worker (arq) + Redis 7 (:6388)                                  │
└──────────────────────────────────────────────────────────────────┘
```

### § 4.1. Поток проверки задания (авто)

1. Ученик отвечает в плеере → UI показывает оптимистичный результат
   (лёгкая клиентская валидация формата, **не вердикт**).
2. `POST /api/v1/attempts/{id}/answers` → API вызывает
   `engine.check(exercise, answer)` → вердикт `correct | incorrect | partial`.
3. Ответ + вердикт сохраняются; `progress` пересчитывается (EMA-мастерство).
4. Подсказки — лестница (как в ai_chessclass): каждая следующая снижает балл.
5. Итог попытки: `POST /attempts/{id}/finish` → score, статус, запись в аудит.

### § 4.2. Поток загрузки решения (рукописная работа)

1. Ученик прикрепляет фото/скан → `POST /api/v1/submissions` (multipart).
2. Валидация: MIME (jpeg/png/webp/pdf), размер ≤ 10 МБ, антивирус-хук (позже).
3. Файл → S3 `ruschool-submissions/{studentId}/{attemptId}/{uuid}.{ext}`;
   в БД — только метаданные (никогда — байты в БД).
4. Статус `uploaded` → учитель видит в кабинете → ревью: вердикт + комментарий.
5. OCR + автопроверка рукописного — бэклог (KI-003), воркер arq уже готов.

### § 4.3. Контент-конвейер

`учебник → карта тем (аналитик) → lesson JSON (методист/агент) →
валидация (schema + pytest) → ревью (status: draft → review → published) →
импорт в БД (seed/CLI) → раздача классам через assignments`.
Подробно — [../CONTENT_MODEL.md](../CONTENT_MODEL.md).

---

## § 5. Модель данных (эскиз; полный DDL — [SPEC.md](SPEC.md))

| Сущность | Ключевые поля | Примечание |
| :--- | :--- | :--- |
| `users` | id, role (student/teacher/parent/admin), display_name, email?, password_hash (Argon2id), age_group | ученик: минимум ПДн, email не обязателен |
| `classes` | id, name, grade, school_year, owner_teacher_id, invite_code | паттерн ai_chessclass S-40 |
| `class_members` | class_id, student_id, joined_at | изоляция через RLS |
| `parent_links` | parent_id, student_id | связь родитель↔ученик |
| `consents` | id, parent_id, student_id, scope, granted_at, revoked_at | parental consent enforcement |
| `courses` | id, subject, grade, version, title, textbook_refs (JSONB) | курс = предмет × класс |
| `units` | id, course_id, order, title | раздел программы |
| `lessons` | id, unit_id, slug, title, content_json (JSONB), schema_version, status | контент из content/ |
| `assignments` | id, class_id, lesson_id, kind (classwork/homework), due_at, created_by | назначение классу |
| `attempts` | id, student_id, assignment_id?, lesson_id, started_at, finished_at, score, status | попытка |
| `answers` | attempt_id, exercise_id, payload (JSONB), verdict, score, hints_used | вердикт engine |
| `submissions` | id, student_id, attempt_id?, exercise_id?, file_key, mime, size, status, teacher_comment | файл в S3 |
| `progress` | student_id, lesson_id, mastery (EMA), attempts_count, last_activity_at | дашборды |
| `audit_logs` | id, actor_id, action, target, at, meta (JSONB) | все значимые действия |

**Правила:** все даты — UTC (timestamptz); id — UUID; мягкое удаление там, где
нужен retention; RLS-политики изоляции классов — на уровне БД (паттерн S-72).

---

## § 6. Безопасность и приватность

1. **RBAC + object-level authorization:** guard на роль + BOLA-хелперы
   («403 на чужой объект», кросс-тенантные тесты — паттерн ai_chessclass S-91).
2. **Изоляция классов:** PostgreSQL RLS (S-72) — ученик видит только свой класс.
3. **Дети и 152-ФЗ:** минимум ПДн; вход ученика по инвайт-коду класса + логину;
   родительское согласие до активации (consent enforcement, S-75/S-83);
   retention и DSAR-удаление (S-98); хостинг в РФ для prod.
4. **Загрузки:** whitelist MIME, лимит размера, случайные имена (uuid),
   приватный bucket, выдача только через подписанные ссылки с TTL.
5. **Engine без eval:** пользовательский ввод никогда не исполняется как код;
   sympy-парсинг с ограничениями (длина, глубина, таймаут).
6. **Секреты:** только env/.env (не в git); gitleaks-гейт; hash-lock зависимостей.
7. **Аудит:** входы, смена ролей, ревью решений, действия классов — в audit_logs.
8. **Транспорт:** edge TLS/HSTS в prod (deploy/nginx), security headers, CSP.

---

## § 7. Масштабирование и наблюдаемость

- API stateless → горизонтальное масштабирование; сессии — JWT, не память.
- Тяжёлые операции — arq-воркеры (идемпотентность, DLQ, retry/backoff — S-73/S-76).
- Контент read-heavy → кэш уроков в Redis; CDN для медиа позже.
- Наблюдаемость (этап F): structlog → OTel Collector → Prometheus/Grafana/Tempo,
  алерты в Telegram (паттерн S-82); метрики p95/error-rate/cost-per-student.
- Бэкапы: pg_dump + offsite S3 (aes-256), restore-smoke в CI (S-93).

---

## § 7a. ИИ-контур: ассистент, учитель, LLM-шлюз, админка (этап G, S-27…S-31)

**Два ИИ-домена с разной педагогической ролью (ADR-011):**

| Домен | Роль | Ограничения |
| :--- | :--- | :--- |
| **ИИ-ассистент** | подсказывает ученику: сократические вопросы, наводящие шаги, объяснение ошибки | НЕ решает за ученика, НЕ даёт готовый ответ, НЕ повторяет теорию урока вместо выполнения задания; работает внутри лестницы подсказок (балл снижается); детерминированный engine остаётся авторитетным для автопроверяемых типов |
| **ИИ-учитель** | помогает учителю проверять: анализ загруженных решений, проверка хода рассуждений, флаги античита (в т.ч. «подозрение на помощь ИИ») | только ФЛАГИ и рекомендации, итоговое решение — за учителем-человеком (паттерн античит 2.0 ai_chessclass); никаких автонаказаний |

**LLM-шлюз (ADR-010, паттерн RouterAI из ai_chessclass):**
- Абстракция `ILLMProvider`; провайдеры: зарубежные OpenAI-compatible (DeepSeek/OpenAI/…),
  локальные **LM Studio** и **Ollama** (OpenAI-compatible API), российские **YandexGPT**
  и **GigaChat** (нативные адаптеры).
- Маршрутизация по задаче/уровню, квоты и бюджеты (FinOps: `llm_calls`, `usage_daily`),
  fallback cloud → local → детерминированный fallback; circuit breaker/backoff.
- **Ключи:** только env/secret manager, per-provider, ротация; никогда в git/логах;
  управление через админку (поля write-only).
- **Приватность (152-ФЗ, KI-011):** PII-маскирование перед внешними провайдерами,
  consent enforcement для ИИ-функций, локальные провайдеры для чувствительных данных,
  аудит всех LLM-вызовов.

**Админка (S-30):** пользователи/роли (student/teacher/parent/admin/auditor), классы,
контент (draft/review/published), провайдеры/ключи/квоты/маршруты LLM, флаги античита,
аудит, метрики. RBAC + object-level authorization (ADR-004/005).

---

## § 8. ADR-журнал

Формат: Контекст → Решение → Альтернативы → Последствия. Индекс — [adr/README.md](adr/README.md).

### ADR-001 — Наследование стека ai_chessclass
- **Контекст:** нужен стек для большой платформы; у команды есть production-проект
  ai_chessclass (v1.0.1, 100+ спринтов) в том же домене (школьники/учителя/классы).
- **Решение:** Python 3.12 + FastAPI + SQLAlchemy 2.0 async + Alembic, PostgreSQL 17,
  Redis 7 + arq, React 19 + TS + Vite, Playwright + axe-core, ruff/mypy/pip-audit/gitleaks.
- **Альтернативы:** TS-монорепо (NestJS + React) — единый язык, но нет production-опыта
  команды и готовых паттернов; .NET (IIChatTools) — сильный опыт, но веб-домен школы
  уже реализован на Python-стеке.
- **Последствия:** переиспользование кода/паттернов auth, classes, consent, audit,
  CI; доменные модули копируются и адаптируются, а не пишутся с нуля.

### ADR-002 — Content-as-code: уроки — JSON в git
- **Контекст:** контент создаётся методистами и агентами, нужен контроль версий,
  ревью и валидация; учебники — источник тем, но не текст (лицензии, KI-002).
- **Решение:** `content/<subject>/grade-XX/unit-YY/lesson-*.json`, схема
  `lesson.v1.schema.json` (JSON Schema 2020-12) + pydantic-модели в backend;
  pytest-валидация всего контента в CI; статусы draft/review/published.
- **Альтернативы:** CMS/БД-редактор — сложнее ревью и диффы; Markdown — слабая
  структура для автопроверки.
- **Последствия:** контент-конвейер воспроизводим; изменения контента — через PR
  и методическое ревью; схема версионируется (schemaVersion).

### ADR-003 — Сервер-авторитетный детерминированный engine
- **Контекст:** автопроверка должна быть воспроизводимой и защищённой от накрутки;
  клиентский код недоверенный.
- **Решение:** `backend/engine` — чистая функция `check(exercise, answer) -> Verdict`,
  без I/O и случайности; типы: numeric (Decimal + tolerance), fraction (Fraction),
  choice/choice_set, ordering, matching, text (нормализация). Клиент — только
  оптимистичный UI. Golden-тесты на каждый тип, покрытие engine ≥ 90%.
- **Альтернативы:** изоморфный TS-engine — двойная реализация и рассинхрон;
  LLM-проверка — недетерминизм и цена (оставлена для эссе/открытых ответов позже).
- **Последствия:** алгебра 7+ потребует CAS (sympy) — отдельный спринт S-15 (KI-005).

### ADR-004 — PostgreSQL 17 + RLS-изоляция классов
- **Контекст:** мультитенантность «класс»; утечка данных детей недопустима.
- **Решение:** одна БД, RLS-политики по class_id (паттерн ai_chessclass S-72),
  BOLA-хелперы на уровне API + кросс-тенантные тесты.
- **Альтернативы:** schema-per-tenant — дороже миграции; отдельная БД на школу —
  преждевременно.
- **Последствия:** Alembic-миграции включают политики; тесты обязаны проверять 403.

### ADR-005 — Auth: Argon2id + JWT access + refresh-cookie с ротацией
- **Контекст:** роли student/teacher/parent/admin; дети; требования к сессиям.
- **Решение:** паттерн ai_chessclass: Argon2id, access-JWT 15 мин, refresh в
  HttpOnly-cookie 30 дн с ротацией и reuse-detection, rate-limit/lockout,
  RS256/JWKS на prod-этапе. Ученик входит по инвайт-коду класса + логину (без email).
- **Альтернативы:** сессионные cookie — проще, но хуже для мобильных клиентов позже.
- **Последствия:** домен auth адаптируется из ai_chessclass; consent enforcement
  до активации ученика.

### ADR-006 — Решения школьников: S3/MinIO + ручное ревью в MVP
- **Контекст:** рукописные работы — фото/сканы; OCR не готов.
- **Решение:** S3-совместимое хранилище (MinIO в dev), приватный bucket,
  uuid-имена, подписанные ссылки; статус uploaded → ревью учителя → вердикт.
  OCR — бэклог (KI-003), очередь arq заложена.
- **Альтернативы:** файлы на диске API — ломает масштабирование и бэкапы;
  байты в БД — раздувает БД.
- **Обновление 2026-12-01 (S-06, KI-018):** prod-хранилище решений — S3-совместимое
  облако в РФ (**Yandex Object Storage** — основной кандидат; альтернативы: Selectel,
  VK Cloud, self-hosted MinIO из исходников). S3-абстракция в коде не меняется
  (endpoint/keys/bucket — env); dev — MinIO (KI-009). Окончательный выбор и retention —
  к v0.1.0 (совместно с KI-015).
- **Последствия:** +1 сервис в compose (minio :9040/9041); лимиты MIME/размера.
- **Обновление 2026-11-30 (S-01, KI-009):** официальные образы `minio/minio`
  удалены с Docker Hub. Dev использует frozen `bitnamilegacy/minio:2025.7.23-debian-12-r5`
  (pinned digest, обновления не выходят — риск зафиксирован). Prod-решение —
  мини-ADR Lead до S-06: приоритет — S3-совместимое облако в РФ (Yandex Object
  Storage / Selectel / VK Cloud, соответствует 152-ФЗ); альтернативы — сборка
  MinIO из исходников с hash-пиннингом, SeaweedFS/Garage. S3-абстракция в коде
  не меняется.

### ADR-007 — Frontend: React 19 SPA + a11y-гейт
- **Контекст:** аудитория — дети 6–17 лет; нужна доступность и крупные элементы.
- **Решение:** React 19 + Vite SPA; ui-kit в shared; axe-core-гейт в e2e
  (минимум 20 маршрутов на зрелом этапе); RU-локализация с первого дня,
  крупные тач-цели (≥ 44px), без тёмных паттернов.
- **Альтернативы:** SSR/Next — SEO не нужен (закрытая платформа), сложнее инфр.
- **Последствия:** PWA/offline — бэклог S-24; мобильный веб — приоритет вёрстки.

### ADR-008 — Порты и docker-изоляция от соседних проектов
- **Контекст:** на машине разработчика живут ai_chessclass (5438/6384/8020/3200,
  staging 5440/6387/8032/3202, e2e 8021/3201/6386) и другие проекты.
- **Решение:** dev: pg **5441**, redis **6388**, api **8040**, web **3210**,
  minio **9040/9041**; e2e: pg **5442**, redis **6389**, api **8041**, web **3211**;
  staging (позже): pg **5443**, redis **6390**, api **8042**, web **3212**,
  edge **8090/8453**. Контейнеры `ruschool-*`, сеть `ruschool-net`,
  volumes `ruschool_pgdata`/`ruschool_redisdata`/`ruschool_miniodata`.
- **Альтернативы:** дефолтные порты — конфликт с соседями.
- **Последствия:** изменение порта — только через новый ADR; `docker ps` перед
  любым docker-действием; никаких `docker system prune -a` без подтверждения.

### ADR-009 — Процесс: спринты S-XX + отчёты + CI-гейты + doc-lint
- **Контекст:** 4 агента + lead; нужна предсказуемая интеграция и «один факт —
  один источник».
- **Решение:** спринты S-XX (нумерация сквозная), отчёты
  `docs/sprint-reports/S-XX-YYYY-MM-DD.md` (7 разделов, RULES § 7); гейты:
  ruff → mypy → alembic → seeds → pytest → pip-audit → doc-lint; frontend
  Vitest → tsc/build; e2e Playwright + axe; gitleaks; docker build.
  `scripts/doc_lint.py` синхронизирует счётчики тестов/миграций и версии.
- **Альтернативы:** свободный процесс — рассинхрон агентов и документации.
- **Последствия:** спринт не закрывается при красных гейтах; документация —
  в том же коммите, что и код.

### ADR-010 — LLM-шлюз: провайдеры, ключи, квоты
- **Контекст:** ИИ-ассистент/учитель требуют LLM; нужны зарубежные, локальные (LM Studio,
  Ollama) и российские (YandexGPT, GigaChat) модели; управление ключами и расходами.
- **Решение:** единый шлюз `ILLMProvider` (паттерн RouterAI ai_chessclass): адаптеры
  провайдеров, маршруты по задаче/уровню, квоты/бюджеты (FinOps), fallback cloud→local→
  детерминированный, circuit breaker/backoff; ключи — env/secret manager, ротация,
  write-only в админке; PII-маскирование перед внешними вызовами (KI-011).
- **Альтернативы:** прямые вызовы SDK в доменах — дублирование, нет квот/fallback;
  единственный провайдер — vendor lock-in и риски 152-ФЗ.
- **Последствия:** домен `llm/` в backend; админка провайдеров (S-30); локальные
  LM Studio/Ollama как privacy-fallback; аудит LLM-вызовов.

### ADR-011 — Педагогическая политика ИИ и античит
- **Контекст:** ИИ не должен решать за ученика; учитель должен видеть, как сделано
  задание и не помогал ли ИИ.
- **Решение:** ассистент — сократические подсказки без готовых ответов и без повторения
  урока (guardrails в промпте + пост-фильтр ответа); учитель-ИИ — анализ решений и
  флаги античита (low_effort, plagiarism_suspected, ai_assistance_suspected,
  profile_mismatch — паттерн ai_chessclass), решение только за учителем-человеком;
  детерминированный engine авторитетен для автопроверяемых типов.
- **Альтернативы:** ИИ-автооценка открытых ответов — недетерминизм и риск ошибок;
  автонаказание по флагам — недопустимо в детской платформе.
- **Последствия:** промпт-политики и пост-фильтры; UI флагов в кабинете учителя;
  аудит; эссе/сочинения — ревью учителя с ИИ-ассистом, не автовердикт.

### ADR-012 — Математическая визуализация: KaTeX + декларативные фигуры (SVG)
- **Контекст:** 7 класс требует формул и графиков (алгебра: линейная функция,
  степени; геометрия: чертежи; вероятность: гистограммы) — с печатью, a11y и без
  внешних сервисов (152-ФЗ).
- **Решение:** формулы — **KaTeX** (~30 KB gz, MathML-выход; remark-math +
  rehype-katex + sanitize) во всех текстовых полях; графики/чертежи —
  декларативный `figure` JSON в lesson.v1 v1.2 (8 kinds), рендер собственным
  SVG-компонентом (детерминизм, печать, `<title>/<desc>`); `expr` — ограниченный
  парсер без `eval` (только для отображения).
- **Альтернативы:** MathJax 4 — тяжелее, нужен только для экзотических пакетов;
  Desmos/GeoGebra — внешние сервисы (данные детей, лицензии, офлайн);
  интерактив Mafs/JSXGraph — отложен до v0.3+.
- **Последствия:** schema v1.2 (`figure`); KaTeX в async-чанке урока; бюджет
  lesson-маршрута ≤160 KB gz; CAS-проверка выражений — S-15 (это не визуализация).

---

## § 9. Открытые вопросы

1. Лицензионная модель контента учебников (KI-002) — юр. решение до публичного релиза.
2. OCR-провайдер для рукописных решений (KI-003) — локальный (Tesseract-класс) vs облачный; влияет на 152-ФЗ.
3. CAS для алгебры 7+ (KI-005) — границы sympy-парсинга и таймауты.
4. Модель согласия для школ (юрлицо) vs родителей (физлица) — уточнить у юриста.
5. Remote-репозиторий и организация GitHub (KI-004) — до S-01.
