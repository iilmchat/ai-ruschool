# Release notes — v0.7.0 (2026-12-04)

**Восьмой релиз: админка (API + UI) — провайдеры LLM, ключи, квоты, аудит.**

## Что вошло

- **Админка-API** (S-19a, ADR-014): пользователи (роль/активность,
  self-protection), классы (агрегаты без ПДн), `llm_providers`
  (openai/ollama/lmstudio/yandexgpt/gigachat) с **Fernet-шифрованием ключей**
  (`LLM_KEK`), маска `sk-***last4`, write-only ротация; квоты/FinOps
  (`llm_usage`, лимиты, hard-stop); аудит `admin.*` (append-only, без секретов);
  rate-limit, 403/401.
- **UI-админка** (S-19b): 5 табов — «Пользователи», «Классы», «Провайдеры LLM»,
  «Квоты», «Аудит»; поиск/фильтры/подтверждения; маска ключей (полный ключ
  никогда не в DOM); self-protection; прогресс-бары квот с предупреждением >80 %;
  фильтры аудита; axe 0 light/dark; 360–420 px.
- Миграции: `s19_llm_admin` (провайдеры/usage), `s20_llm_extra` (extra JSONB).

## Приёмка

- **Admin API live — 10/10:** users/classes без ПДн; создание провайдера; `PUT`
  ключ → `sk-***1234` (плейнтекста нет), аудит `key_rotated` без секрета, квоты,
  `student → 403`, `anon → 401`, self-protection, soft-delete; `extra.folderId`
  для YandexGPT обновляется.
- **UI e2e:** 32 теста, admin видит `/admin`, учитель — редирект; ключ в DOM
  только `sk-***7777`; axe 0 на всех 5 табах light/dark; мобильный без скролла.
- Backend: **227 passed** (S-20a); frontend **193 tests** (184 defs); валидатор
  **530/530**; doc-lint 4/0; CI зелёный.

## Ограничения

- Роль `auditor` (read-only аудит) — отложена; аудит показывает `actorId` (в
  контракте S-19a нет display name).
- Admin-мок живёт в памяти вкладки (сбрасывается при перезагрузке).
- Ключи: окончательная защита секретов — на backend (ADR-014); UI только маска.
- AI-эндпоинты `/ai/hint` (S-20b) и `/ai/review-assist` (S-21) — следующими
  релизами; PII-маскирование промптов — S-22.

## Дальше

- **v0.8.0** — LLM-шлюз + `/ai/hint` (guardrails); затем S-21 (AI-учитель,
  флаги античита), S-22 (FinOps/PII), v1.0.
