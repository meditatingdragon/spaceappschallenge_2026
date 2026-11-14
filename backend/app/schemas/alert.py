from __future__ import annotations
from datetime import datetime
from enum import Enum
from typing import Optional
from uuid import UUID
from pydantic import BaseModel, ConfigDict


class AlertSeverity(str, Enum):
    ADVISORY = "ADVISORY"
    ELEVATED = "ELEVATED"
    CRITICAL = "CRITICAL"


class NotificationChannel(str, Enum):
    UI = "UI"
    VOICE = "VOICE"


class HealthAlertRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: UUID
    mission_id: UUID
    crew_member_id: UUID
    source_assessment_id: Optional[UUID] = None
    severity: AlertSeverity
    category: str
    message: str
    recommended_action: str
    acknowledged: bool
    created_at: datetime


class NotificationRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: UUID
    mission_id: UUID
    crew_member_id: UUID
    alert_id: Optional[UUID] = None
    title: str
    body: str
    channel: NotificationChannel
    is_read: bool
    created_at: datetime


class UnreadCountResponse(BaseModel):
    crew_member_id: UUID
    unread_count: int


class MarkAllReadResponse(BaseModel):
    crew_member_id: UUID
    updated_count: int

