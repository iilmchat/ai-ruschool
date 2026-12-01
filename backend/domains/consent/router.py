"""Роутер /api/v1/consents (SPEC § 2, KI-007): согласия родителей.

Выдача/отзыв — только parent со связью ``parent_links``. Просмотр статуса —
admin, сам ученик, связанный родитель или учитель ученика (BOLA).
"""

import uuid
from datetime import datetime
from typing import Annotated, Literal

from fastapi import APIRouter, Depends, Query, status

from app.base import CamelModel
from app.deps import CurrentUser, DbSession, require_role
from app.schemas import Envelope
from domains.audit import service as audit_svc
from domains.auth.models import User
from domains.consent import service as consent_svc

router = APIRouter(prefix="/api/v1/consents", tags=["consents"])

ParentOnly = Annotated[User, Depends(require_role("parent"))]
ConsentScope = Literal["personal_data", "media"]


class ConsentGrantIn(CamelModel):
    """Выдать согласие ученику по scope."""

    student_id: uuid.UUID
    scope: ConsentScope = "personal_data"


class ConsentRevokeIn(CamelModel):
    """Отозвать согласие ученика по scope."""

    student_id: uuid.UUID
    scope: ConsentScope = "personal_data"


class ConsentOut(CamelModel):
    """Строка согласия (история сохраняется)."""

    id: str
    parent_id: str
    student_id: str
    scope: str
    granted_at: datetime | None
    revoked_at: datetime | None


class ScopeStateOut(CamelModel):
    """Состояние по одному scope."""

    scope: str
    granted: bool
    granted_at: datetime | None
    revoked_at: datetime | None


class ConsentStatusOut(CamelModel):
    """Сводный статус согласий ученика."""

    student_id: str
    required: bool
    status: str
    age_group: str
    scopes: list[ScopeStateOut]


def _state_out(state: consent_svc.ConsentState) -> ConsentStatusOut:
    return ConsentStatusOut(
        student_id=str(state.student_id),
        required=state.required,
        status=state.status,
        age_group=state.age_group,
        scopes=[
            ScopeStateOut(
                scope=item.scope,
                granted=item.granted,
                granted_at=item.granted_at,
                revoked_at=item.revoked_at,
            )
            for item in state.scopes
        ],
    )


@router.post("", status_code=status.HTTP_201_CREATED, response_model=Envelope[ConsentOut])
async def grant_consent(
    payload: ConsentGrantIn, parent: ParentOnly, session: DbSession
) -> Envelope[ConsentOut]:
    """Выдать согласие родителя на обработку данных ученика."""
    row = await consent_svc.grant(
        session, parent, payload.student_id, payload.scope
    )
    await audit_svc.record(
        session,
        parent,
        "consent.granted",
        target=audit_svc.user_target(payload.student_id),
        meta={"scope": payload.scope},
    )
    return Envelope(
        data=ConsentOut(
            id=str(row.id),
            parent_id=str(row.parent_id),
            student_id=str(row.student_id),
            scope=row.scope,
            granted_at=row.granted_at,
            revoked_at=row.revoked_at,
        )
    )


@router.post("/revoke", response_model=Envelope[ConsentStatusOut])
async def revoke_consent(
    payload: ConsentRevokeIn, parent: ParentOnly, session: DbSession
) -> Envelope[ConsentStatusOut]:
    """Отозвать согласие родителя (история сохраняется)."""
    state = await consent_svc.revoke(
        session, parent, payload.student_id, payload.scope
    )
    await audit_svc.record(
        session,
        parent,
        "consent.revoked",
        target=audit_svc.user_target(payload.student_id),
        meta={"scope": payload.scope},
    )
    return Envelope(data=_state_out(state))


@router.get("/status", response_model=Envelope[ConsentStatusOut])
async def consent_status(
    user: CurrentUser,
    session: DbSession,
    student_id: uuid.UUID = Query(alias="studentId"),
) -> Envelope[ConsentStatusOut]:
    """Статус согласий ученика для ученика, родителя, учителя или admin."""
    await consent_svc.ensure_can_view(session, user, student_id)
    state = await consent_svc.get_state(session, student_id)
    return Envelope(data=_state_out(state))
