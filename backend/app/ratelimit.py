"""Rate-limit и lockout аутентификации на Redis (ADR-005, S-11b).

Lockout привязан к аккаунту (email/login), IP — вторая линия защиты. Окна
фиксированные, счётчики в Redis. Все пороги/окна вынесены в настройки
(``RATELIMIT_*`` env, дефолты — прежние значения S-04) и читаются при каждом
вызове: тесты и окружения могут переопределять их без правки кода.

Превышение лимита — 429 с кодом ``rate_limited`` в конверте (SPEC § 1).
"""

from redis.asyncio import Redis

from app.config import settings
from app.errors import too_many_requests

ACCOUNT_FAIL_KEY = "ruschool:lockout:fail:account:{account}"
ACCOUNT_LOCK_KEY = "ruschool:lockout:account:{account}"
IP_FAIL_KEY = "ruschool:lockout:fail:ip:{ip}"
IP_LOCK_KEY = "ruschool:lockout:ip:{ip}"


def _normalize(account: str) -> str:
    return account.strip().lower()


def _account_fail_key(account: str) -> str:
    return ACCOUNT_FAIL_KEY.format(account=_normalize(account))


def _account_lock_key(account: str) -> str:
    return ACCOUNT_LOCK_KEY.format(account=_normalize(account))


def _ip_fail_key(ip: str) -> str:
    return IP_FAIL_KEY.format(ip=ip)


def _ip_lock_key(ip: str) -> str:
    return IP_LOCK_KEY.format(ip=ip)


async def is_locked_out(redis: Redis, *, account: str, ip: str) -> bool:
    """True, если аккаунт или IP временно заблокированы."""
    if await redis.exists(_account_lock_key(account)):
        return True
    return bool(await redis.exists(_ip_lock_key(ip)))


async def register_auth_failure(redis: Redis, *, account: str, ip: str) -> None:
    """Учесть неудачный вход: порог/окно/длительность — из настроек."""
    account_key = _account_fail_key(account)
    account_count = await redis.incr(account_key)
    if account_count == 1:
        await redis.expire(account_key, settings.ratelimit_auth_fail_window_s)
    if account_count >= settings.ratelimit_auth_fail_threshold:
        await redis.set(
            _account_lock_key(account), "1", ex=settings.ratelimit_auth_lockout_s
        )
        await redis.delete(account_key)

    ip_key = _ip_fail_key(ip)
    ip_count = await redis.incr(ip_key)
    if ip_count == 1:
        await redis.expire(ip_key, settings.ratelimit_auth_ip_fail_window_s)
    if ip_count >= settings.ratelimit_auth_ip_fail_threshold:
        await redis.set(
            _ip_lock_key(ip), "1", ex=settings.ratelimit_auth_ip_lockout_s
        )
        await redis.delete(ip_key)


async def clear_account_failures(redis: Redis, account: str) -> None:
    """Сбросить счётчик неудач после успешного входа (lockout не трогаем)."""
    await redis.delete(_account_fail_key(account))


async def enforce_rate_limit(
    redis: Redis, bucket: str, limit: int, window_s: int
) -> None:
    """Fixed-window счётчик по bucket; при превышении — 429 ``rate_limited``."""
    key = f"ruschool:rl:{bucket}"
    count = await redis.incr(key)
    if count == 1:
        await redis.expire(key, window_s)
    if count > limit:
        raise too_many_requests(
            f"Слишком много запросов (не более {limit} за {window_s} c)"
        )
