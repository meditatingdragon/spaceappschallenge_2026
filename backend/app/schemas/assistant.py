from __future__ import annotations
from datetime import datetime, timezone
from enum import Enum
from typing import Any, Dict, List, Optional
from uuid import UUID
from pydantic import BaseModel, ConfigDict, Field


class DialogueRole(str, Enum):
    USER = "USER"
    ASSISTANT = "ASSISTANT"


class ActionType(str, Enum):
    NAVIGATE = "NAVIGATE"
    LOG_METRIC = "LOG_METRIC"
    TRIGGER_CHECK = "TRIGGER_CHECK"
    COACHING_MODE = "COACHING_MODE"
    RECORD_VITAL = "RECORD_VITAL"


class ToolAction(BaseModel):
    action: ActionType
    target: str = Field(default="")
    payload: Optional[Dict[str, Any]] = None


class AssistantChatRequest(BaseModel):
    crew_member_id: Optional[UUID] = None
    mission_id: Optional[UUID] = None
    message: str = Field(..., min_length=1, max_length=1000)


class AssistantChatResponse(BaseModel):
    reply: str
    status_summary: Optional[str] = None
    tool_actions: List[ToolAction] = []
    created_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))


class ProactivePromptRead(BaseModel):
    crew_member_id: UUID
    mission_id: UUID
    prompt_type: str  # OVERDUE_DAILY, UPCOMING_EVA, FATIGUE_CHECK, ALERT_FOLLOW_UP
    message: str
    target_route: str
    priority: str  # NORMAL, HIGH, CRITICAL


class AssistantTurnRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: UUID
    mission_id: UUID
    crew_member_id: UUID
    role: DialogueRole
    transcript: str
    tool_actions: List[Dict[str, Any]] = []
    created_at: datetime

