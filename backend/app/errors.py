"""Единые HTTP-ошибки API: код + сообщение в конверте (SPEC § 1, KI-016).

Каждая ошибка несёт машиночитаемый ``code``, который handler ``app.main``
кладёт в ``data.code``. Набор кодов согласован с UI S-07 и расширен S-05.
"""

from typing import Any

from fastapi import HTTPException


class ApiError(HTTPException):
    """HTTP-ошибка с машиночитаемым кодом для ``data.code``."""

    def __init__(
        self,
        status_code: int,
        code: str,
        detail: str,
        headers: dict[str, str] | None = None,
    ) -> None:
        super().__init__(status_code=status_code, detail=detail, headers=headers)
        self.code = code


def unauthorized(
    detail: str = "Требуется авторизация", *, code: str = "unauthorized"
) -> ApiError:
    """401: нет или просрочен access-токен."""
    return ApiError(
        401, code, detail, headers={"WWW-Authenticate": "Bearer"}
    )


def invalid_credentials(
    detail: str = "Неверный email или пароль",
) -> ApiError:
    """401: неверные учётные данные (без раскрытия причины)."""
    return unauthorized(detail, code="invalid_credentials")


def refresh_invalid(detail: str = "Refresh-токен недействителен") -> ApiError:
    """401: refresh отсутствует, просрочен или отозван."""
    return unauthorized(detail, code="refresh_invalid")


def forbidden(detail: str = "Недостаточно прав") -> ApiError:
    """403: роль или владение объектом не позволяют действие."""
    return ApiError(403, "forbidden", detail)


def not_found(detail: str = "Объект не найден", *, code: str = "not_found") -> ApiError:
    """404: объекта не существует (или он скрыт от текущего пользователя)."""
    return ApiError(404, code, detail)


def class_not_found(detail: str = "Класс не найден") -> ApiError:
    """404: класс не найден."""
    return not_found(detail, code="class_not_found")


def assignment_not_found(detail: str = "Назначение не найдено") -> ApiError:
    """404: назначение не найдено."""
    return not_found(detail, code="assignment_not_found")


def attempt_not_found(detail: str = "Попытка не найдена") -> ApiError:
    """404: попытка не найдена."""
    return not_found(detail, code="attempt_not_found")


def lesson_not_published(detail: str = "Урок не опубликован") -> ApiError:
    """404: урок существует, но недоступен ученику (draft/review)."""
    return not_found(detail, code="lesson_not_published")


def consent_required(detail: str = "Нужно согласие родителя") -> ApiError:
    """403: ребёнок/подросток без действующего согласия на обработку данных."""
    return ApiError(403, "consent_required", detail)


def submission_not_found(detail: str = "Загрузка не найдена") -> ApiError:
    """404: загрузка решения не найдена."""
    return not_found(detail, code="submission_not_found")


def invalid_file_type(detail: str = "Недопустимый тип файла") -> ApiError:
    """422: MIME/расширение/сигнатура файла не из whitelist."""
    return unprocessable(detail, code="invalid_file_type")


def file_too_large(detail: str = "Файл слишком большой") -> ApiError:
    """413: превышен лимит размера загрузки."""
    return ApiError(413, "file_too_large", detail)


def submission_limit_reached(
    detail: str = "Достигнут лимит загрузок по заданию",
) -> ApiError:
    """409: исчерпан лимит загрузок на одно задание."""
    return conflict(detail, code="submission_limit_reached")


def storage_error(detail: str = "Хранилище файлов недоступно") -> ApiError:
    """500: ошибка S3/MinIO."""
    return ApiError(500, "storage_error", detail)


def invalid_provider_kind(detail: str = "Недопустимый kind провайдера") -> ApiError:
    """422: kind не из openai/ollama/lmstudio/yandexgpt/gigachat."""
    return unprocessable(detail, code="invalid_provider_kind")


def invalid_provider_url(detail: str = "Недопустимый baseUrl") -> ApiError:
    """422: baseUrl должен быть http(s)-URL."""
    return unprocessable(detail, code="invalid_provider_url")


def self_protection(detail: str = "Нельзя изменить собственный доступ") -> ApiError:
    """403: администратор не может понизить/деактивировать себя."""
    return ApiError(403, "self_protection", detail)


def email_taken(detail: str = "Email уже зарегистрирован") -> ApiError:
    """409: email занят другим аккаунтом."""
    return ApiError(409, "email_taken", detail)


def conflict(detail: str, *, code: str = "conflict") -> ApiError:
    """409: конфликт уникальности/состояния."""
    return ApiError(409, code, detail)


def unprocessable(detail: str, *, code: str = "validation_error") -> ApiError:
    """422: семантически некорректный запрос."""
    return ApiError(422, code, detail)


def too_many_requests(detail: str) -> ApiError:
    """429: превышен rate-limit или lockout (код ``rate_limited``)."""
    return ApiError(429, "rate_limited", detail)


def internal_error(detail: str = "Внутренняя ошибка сервера") -> ApiError:
    """500: инфраструктурная зависимость недоступна."""
    return ApiError(500, "internal_error", detail)


def ai_unavailable(
    detail: str = "Подсказка временно недоступна — попробуй подсказку урока",
) -> ApiError:
    """503: LLM-шлюз недоступен или квота исчерпана."""
    return ApiError(503, "ai_unavailable", detail)


def sandbox_unavailable(
    detail: str = "Песочница временно недоступна — попробуй позже",
) -> ApiError:
    """503: runner песочницы недоступен или не ответил вовремя."""
    return ApiError(503, "sandbox_unavailable", detail)


def submission_not_ready(
    detail: str = "Работа не готова к AI-анализу",
) -> ApiError:
    """409: работа уже проверена; нужен force для повторного анализа."""
    return ApiError(409, "submission_not_ready", detail)


#: Код по HTTP-статусу для ошибок, поднятых вне наших хелперов (роутинг и т.п.).
STATUS_CODES: dict[int, str] = {
    400: "validation_error",
    401: "unauthorized",
    403: "forbidden",
    404: "not_found",
    405: "not_found",
    409: "conflict",
    413: "file_too_large",
    422: "validation_error",
    429: "rate_limited",
    500: "internal_error",
    503: "ai_unavailable",
}


def code_for_status(status_code: int) -> str:
    """Машиночитаемый код по HTTP-статусу (fallback ``error``)."""
    return STATUS_CODES.get(status_code, "error")


def error_payload(code: str) -> dict[str, Any]:
    """Тело ``data`` для конверта ошибки."""
    return {"code": code}
