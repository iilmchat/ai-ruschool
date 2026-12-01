"""S3/MinIO хранилище решений (ADR-006) и in-memory замена для тестов.

Файлы лежат в приватном bucket; ключ формируется только из UUID (никогда из
имени пользователя). Наружу отдаются подписанные ссылки с TTL. Блокирующий
boto3 вызывается через threadpool, чтобы не блокировать event loop.
"""

import hashlib
import time
from typing import Any, Protocol
from urllib.parse import parse_qs, urlparse

import boto3
from botocore.config import Config
from botocore.exceptions import BotoCoreError, ClientError
from starlette.concurrency import run_in_threadpool
from starlette.requests import Request

from app.config import Settings, settings


class StorageError(RuntimeError):
    """Ошибка S3-хранилища (недоступность, отказ записи/подписи)."""


class StorageLinkExpired(StorageError):
    """Подписанная ссылка истекла (используется in-memory хранилищем)."""


class Storage(Protocol):
    """Минимальный интерфейс хранилища решений."""

    bucket: str

    async def ensure_bucket(self) -> None:
        """Создать bucket, если его нет (идемпотентно)."""

    async def put_object(self, key: str, data: bytes, content_type: str) -> None:
        """Загрузить объект по ключу."""

    async def presigned_get_url(self, key: str, expires_in: int) -> str:
        """Подписанная ссылка на чтение с TTL в секундах."""


class S3Storage:
    """S3-совместимое хранилище на boto3 (MinIO в dev)."""

    def __init__(self, config: Settings) -> None:
        self.bucket = config.s3_bucket
        self._client = self._build_client(
            config, config.s3_endpoint
        )
        # Подпись ссылок может идти через публичный endpoint (dev: localhost,
        # внутри compose: minio). Публичный URL не должен указывать на minio:9000.
        self._presign_client = (
            self._build_client(config, config.s3_public_endpoint)
            if config.s3_public_endpoint
            else self._client
        )

    @staticmethod
    def _build_client(config: Settings, endpoint: str | None) -> Any:
        return boto3.client(
            "s3",
            endpoint_url=endpoint,
            region_name=config.s3_region,
            aws_access_key_id=config.s3_access_key,
            aws_secret_access_key=config.s3_secret_key,
            config=Config(
                signature_version="s3v4",
                s3={
                    "addressing_style": (
                        "path" if config.s3_force_path_style else "virtual"
                    )
                },
                connect_timeout=2,
                read_timeout=10,
                retries={"max_attempts": 1},
            ),
        )

    async def ensure_bucket(self) -> None:
        """Создать bucket при старте, если он ещё не существует."""
        await run_in_threadpool(self._ensure_bucket_sync)

    def _ensure_bucket_sync(self) -> None:
        try:
            self._client.head_bucket(Bucket=self.bucket)
            return
        except ClientError as exc:
            code = exc.response.get("Error", {}).get("Code", "")
            if code not in {"404", "NoSuchBucket", "NotFound"}:
                raise StorageError(f"S3 head_bucket: {code or exc}") from exc
        except BotoCoreError as exc:
            raise StorageError(f"S3 недоступен: {exc}") from exc
        try:
            self._client.create_bucket(Bucket=self.bucket)
        except ClientError as exc:
            code = exc.response.get("Error", {}).get("Code", "")
            if code not in {"BucketAlreadyOwnedByYou", "BucketAlreadyExists"}:
                raise StorageError(f"S3 create_bucket: {code or exc}") from exc

    async def put_object(self, key: str, data: bytes, content_type: str) -> None:
        """Загрузить файл в приватный bucket."""
        try:
            await run_in_threadpool(
                self._client.put_object,
                Bucket=self.bucket,
                Key=key,
                Body=data,
                ContentType=content_type,
            )
        except (ClientError, BotoCoreError) as exc:
            raise StorageError("Не удалось сохранить файл в S3") from exc

    async def presigned_get_url(self, key: str, expires_in: int) -> str:
        """Сгенерировать подписанную GET-ссылку с TTL."""
        if expires_in <= 0:
            raise StorageError("TTL подписанной ссылки должен быть > 0")
        try:
            url: str = await run_in_threadpool(
                self._presign_client.generate_presigned_url,
                "get_object",
                Params={"Bucket": self.bucket, "Key": key},
                ExpiresIn=expires_in,
            )
        except (ClientError, BotoCoreError) as exc:
            raise StorageError("Не удалось подписать ссылку S3") from exc
        return url


class MemoryStorage:
    """In-memory хранилище для тестов: те же контракты, без сети.

    ``fetch_url`` проверяет TTL подписанной ссылки, поэтому тесты могут
    проверить истечение без ожидания реального времени.
    """

    bucket = "memory"

    def __init__(self) -> None:
        self._objects: dict[str, tuple[bytes, str]] = {}

    async def ensure_bucket(self) -> None:
        """В памяти bucket существует всегда."""
        return None

    async def put_object(self, key: str, data: bytes, content_type: str) -> None:
        """Сохранить объект в словарь."""
        self._objects[key] = (data, content_type)

    async def presigned_get_url(self, key: str, expires_in: int) -> str:
        """Ссылка вида ``memory://bucket/key?expires=...&signature=...``."""
        if expires_in <= 0:
            raise StorageError("TTL подписанной ссылки должен быть > 0")
        expires_at = int(time.time()) + expires_in
        signature = hashlib.sha256(f"{key}:{expires_at}".encode()).hexdigest()[:16]
        return (
            f"memory://{self.bucket}/{key}"
            f"?expires={expires_at}&signature={signature}"
        )

    def fetch_url(self, url: str) -> tuple[bytes, str]:
        """Прочитать объект по подписанной ссылке; проверить TTL."""
        parsed = urlparse(url)
        params = parse_qs(parsed.query)
        expires_raw = params.get("expires", ["0"])[0]
        if int(expires_raw) < int(time.time()):
            raise StorageLinkExpired("Ссылка истекла")
        key = parsed.path.lstrip("/")
        if key not in self._objects:
            raise StorageError("Объект не найден")
        return self._objects[key]


def build_storage(config: Settings | None = None) -> Storage:
    """Собрать хранилище по настройкам (memory — для тестов/dev)."""
    active = config or settings
    if active.storage_backend == "memory":
        return MemoryStorage()
    return S3Storage(active)


def get_storage(request: Request) -> Storage:
    """FastAPI-зависимость: хранилище из ``app.state`` (переопределяется в тестах)."""
    storage: Storage = request.app.state.storage
    return storage
