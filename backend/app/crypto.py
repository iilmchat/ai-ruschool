"""Шифрование API-ключей LLM-провайдеров (S-19a, ADR-014).

Fernet с ключом ``LLM_KEK`` (base64 32 байта) из env. В production отсутствие
или некорректность ключа — фатальная ошибка старта; в dev допускается
эфемерный ключ (данные провайдеров не переживут рестарт) с предупреждением.
Секреты никогда не логируются и не возвращаются API.
"""

import logging
from typing import Final

from cryptography.fernet import Fernet, InvalidToken
from starlette.requests import Request

from app.config import Settings, settings

logger = logging.getLogger(__name__)

MASK_PREFIX: Final[str] = "sk-***"


class KeyDecryptionError(RuntimeError):
    """Не удалось расшифровать сохранённый ключ (сменился LLM_KEK)."""


class KeyCipher:
    """Шифрование/дешифрование write-only ключей провайдеров."""

    def __init__(self, raw_key: str | None, *, env: str) -> None:
        if raw_key:
            try:
                self._fernet = Fernet(raw_key.encode("utf-8"))
            except (ValueError, TypeError) as exc:
                raise RuntimeError(
                    "LLM_KEK должен быть base64-ключом Fernet (32 байта)"
                ) from exc
            self.ephemeral = False
            return
        if env == "production":
            raise RuntimeError(
                "LLM_KEK обязателен в production: задайте base64-ключ Fernet"
            )
        self._fernet = Fernet(Fernet.generate_key())
        self.ephemeral = True
        logger.warning(
            "LLM_KEK не задан: используется эфемерный dev-ключ; "
            "ключи провайдеров не переживут рестарт"
        )

    def encrypt(self, value: str) -> str:
        """Зашифровать секрет; результат — строка Fernet."""
        return self._fernet.encrypt(value.encode("utf-8")).decode("ascii")

    def decrypt(self, token: str) -> str:
        """Расшифровать секрет; ошибка — KeyDecryptionError без токена."""
        try:
            return self._fernet.decrypt(token.encode("ascii")).decode("utf-8")
        except (InvalidToken, ValueError, TypeError) as exc:
            raise KeyDecryptionError("Не удалось расшифровать API-ключ") from exc


def mask_api_key(plain: str | None) -> str | None:
    """Маска write-only ключа: ``sk-***last4`` (без хвоста, если короткий)."""
    if not plain:
        return None
    tail = plain[-4:] if len(plain) >= 4 else ""
    return f"{MASK_PREFIX}{tail}"


def build_key_cipher(config: Settings | None = None) -> KeyCipher:
    """Собрать шифр из настроек (production без ключа падает)."""
    active = config or settings
    return KeyCipher(active.llm_kek, env=active.env)


def get_cipher(request: Request) -> KeyCipher:
    """FastAPI-зависимость: шифр из ``app.state`` (переопределяется в тестах)."""
    cipher: KeyCipher = request.app.state.cipher
    return cipher
