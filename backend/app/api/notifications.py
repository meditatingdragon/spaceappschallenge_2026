from __future__ import annotations
from typing import List, Optional
from uuid import UUID
from pydantic import BaseModel
from fastapi import APIRouter, Depends, Query, status
from sqlalchemy.ext.asyncio import AsyncSession
from app.core.database import get_db
from app.schemas.alert import (
    MarkAllReadResponse,
    NotificationRead,
    UnreadCountResponse,
)
from app.services.alert_service import (
    get_unread_count,
    list_notifications,
    mark_all_notifications_read,
    mark_notification_read,
)

router = APIRouter(prefix="/api/notifications", tags=["Notifications"])


class MarkAllReadRequest(BaseModel):
    crew_member_id: UUID


@router.get("", response_model=List[NotificationRead], status_code=status.HTTP_200_OK)
async def api_list_notifications(
    crew_member_id: Optional[UUID] = Query(None),
    mission_id: Optional[UUID] = Query(None),
    is_read: Optional[bool] = Query(None),
    db: AsyncSession = Depends(get_db),
) -> List[NotificationRead]:
    notifications = await list_notifications(
        db,
        crew_member_id=crew_member_id,
        mission_id=mission_id,
        is_read=is_read,
    )
    return [NotificationRead.model_validate(n) for n in notifications]


@router.get("/unread-count", response_model=UnreadCountResponse, status_code=status.HTTP_200_OK)
async def api_get_unread_count(
    crew_member_id: UUID = Query(...),
    db: AsyncSession = Depends(get_db),
) -> UnreadCountResponse:
    count = await get_unread_count(db, crew_member_id)
    return UnreadCountResponse(
        crew_member_id=crew_member_id,
        unread_count=count,
    )


@router.patch("/{notification_id}/read", response_model=NotificationRead, status_code=status.HTTP_200_OK)
async def api_mark_notification_read(
    notification_id: UUID,
    db: AsyncSession = Depends(get_db),
) -> NotificationRead:
    notif = await mark_notification_read(db, notification_id)
    return NotificationRead.model_validate(notif)


@router.post("/mark-all-read", response_model=MarkAllReadResponse, status_code=status.HTTP_200_OK)
async def api_mark_all_read(
    payload: MarkAllReadRequest,
    db: AsyncSession = Depends(get_db),
) -> MarkAllReadResponse:
    updated = await mark_all_notifications_read(db, payload.crew_member_id)
    return MarkAllReadResponse(
        crew_member_id=payload.crew_member_id,
        updated_count=updated,
    )

