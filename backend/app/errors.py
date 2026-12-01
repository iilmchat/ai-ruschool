"""Единые HTTP-ошибки API: деталь попадает в конверт {success,data,message}."""

from fastapi import HTTPException


def unauthorized(detail: str = "Требуется авторизация") -> HTTPException:
    """401: нет или просрочен access-токен."""
    return HTTPException(
        status_code=401, detail=detail, headers={"WWW-Authenticate": "Bearer"}
    )


def forbidden(detail: str = "Недостаточно прав") -> HTTPException:
    """403: роль или владение объектом не позволяют действие."""
    return HTTPException(status_code=403, detail=detail)


def not_found(detail: str = "Объект не найден") -> HTTPException:
    """404: объекта не существует (или он скрыт от текущего пользователя)."""
    return HTTPException(status_code=404, detail=detail)


def conflict(detail: str) -> HTTPException:
    """409: конфликт уникальности/состояния."""
    return HTTPException(status_code=409, detail=detail)


def unprocessable(detail: str) -> HTTPException:
    """422: семантически некорректный запрос."""
    return HTTPException(status_code=422, detail=detail)


def too_many_requests(detail: str) -> HTTPException:
    """429: превышен rate-limit или lockout."""
    return HTTPException(status_code=429, detail=detail)


def internal_error(detail: str = "Внутренняя ошибка сервера") -> HTTPException:
    """500: инфраструктурная зависимость недоступна."""
    return HTTPException(status_code=500, detail=detail)
