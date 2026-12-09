"""FastAPI-зависимости песочницы (S-25/S-26)."""

from typing import Annotated

from fastapi import Depends

from app.config import settings
from domains.sandbox.service import SandboxClient


def get_sandbox_client() -> SandboxClient:
    """Собрать клиент runner из настроек."""
    return SandboxClient(settings.sandbox_url, settings.sandbox_timeout_s)


SandboxDep = Annotated[SandboxClient, Depends(get_sandbox_client)]
