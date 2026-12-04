"""Роутер AI-подсказки: POST /api/v1/ai/hint (S-20b, ADR-011)."""

import uuid
from typing import Annotated

from fastapi import APIRouter, Depends, Request
from pydantic import Field
from redis.asyncio import Redis

from app.base import CamelModel
from app.config import settings
from app.crypto import KeyCipher
from app.deps import DbSession, require_role
from app.errors import internal_error
from app.ratelimit import enforce_rate_limit
from app.schemas import Envelope
from domains.ai import service as ai_svc
from domains.auth.models import User
from domains.llm.gateway import LLMGateway

router = APIRouter(prefix="/api/v1/ai", tags=["ai"])
StudentOnly = Annotated[User, Depends(require_role("student"))]


class HintIn(CamelModel):
    """Запрос подсказки к заданию попытки."""

    attempt_id: uuid.UUID
    exercise_id: str = Field(min_length=1, max_length=32)
    question: str | None = Field(default=None, max_length=500)


class HintOut(CamelModel):
    """Сократическая подсказка без готового ответа."""

    hint: str
    hints_used: int
    provider: str | None


def _redis(request: Request) -> Redis:
    client: Redis | None = getattr(request.app.state, "redis", None)
    if client is None:
        raise internal_error("Redis недоступен")
    return client


def get_gateway(request: Request, session: DbSession) -> LLMGateway:
    """Собрать LLM-шлюз из состояния приложения и сессии запроса."""
    cipher: KeyCipher = request.app.state.cipher
    return LLMGateway(session, _redis(request), cipher)


GatewayDep = Annotated[LLMGateway, Depends(get_gateway)]


@router.post("/hint", response_model=Envelope[HintOut])
async def hint(
    payload: HintIn,
    request: Request,
    student: StudentOnly,
    session: DbSession,
    gateway: GatewayDep,
) -> Envelope[HintOut]:
    """Дать сократическую подсказку владельцу попытки (без утечки эталона)."""
    redis = _redis(request)
    await enforce_rate_limit(
        redis,
        f"ai:hint:student:{student.id}",
        settings.ratelimit_ai_hint_student_limit,
        settings.ratelimit_ai_hint_student_window_s,
    )
    await enforce_rate_limit(
        redis,
        f"ai:hint:attempt:{payload.attempt_id}",
        settings.ratelimit_ai_hint_attempt_limit,
        settings.ratelimit_ai_hint_attempt_window_s,
    )
    result = await ai_svc.generate_hint(
        session,
        student,
        gateway,
        attempt_id=payload.attempt_id,
        exercise_id=payload.exercise_id,
        question=payload.question,
    )
    return Envelope(
        data=HintOut(
            hint=result.hint,
            hints_used=result.hints_used,
            provider=result.provider,
        )
    )
