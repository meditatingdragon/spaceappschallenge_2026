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
    BATCH_RECORD_VITALS = "BATCH_RECORD_VITALS"
    SUBMIT_ASSESSMENT = "SUBMIT_ASSESSMENT"

    # New EVA & Fatigue Tool Actions
    BATCH_RECORD_EVA_VITALS = "BATCH_RECORD_EVA_VITALS"
    SUBMIT_EVA_ASSESSMENT = "SUBMIT_EVA_ASSESSMENT"
    BATCH_RECORD_FATIGUE_VITALS = "BATCH_RECORD_FATIGUE_VITALS"
    SUBMIT_FATIGUE_ASSESSMENT = "SUBMIT_FATIGUE_ASSESSMENT"


class BatchRecordVitalsPayload(BaseModel):
    heart_rate: Optional[int] = Field(None, ge=30, le=220)
    systolic_bp: Optional[int] = Field(None, ge=70, le=240)
    diastolic_bp: Optional[int] = Field(None, ge=40, le=140)
    body_temperature: Optional[float] = Field(None, ge=35.0, le=42.0)
    blood_glucose: Optional[int] = Field(None, ge=40, le=350)
    sleep_hours: Optional[float] = Field(None, ge=0.0, le=24.0)
    mood_score: Optional[int] = Field(None, ge=1, le=10)
    symptoms: List[str] = Field(default_factory=list)


class BatchRecordEVAVitalsPayload(BaseModel):
    heart_rate: Optional[int] = Field(None, ge=35, le=180, description="Pre-EVA heart rate (bpm)")
    systolic_bp: Optional[int] = Field(None, ge=70, le=220, description="Pre-breathe systolic BP (mmHg)")
    diastolic_bp: Optional[int] = Field(None, ge=40, le=140, description="Pre-breathe diastolic BP (mmHg)")
    sleep_last_24h: Optional[float] = Field(None, ge=0.0, le=24.0, description="Sleep in last 24 hours (hrs)")
    sleep_last_48h: Optional[float] = Field(None, ge=0.0, le=48.0, description="Cumulative sleep in last 48 hours (hrs)")
    recent_radiation_msv: Optional[float] = Field(None, ge=0.0, le=50.0, description="Dosimeter radiation (mSv)")
    ear_fullness_sinus_block: Optional[bool] = Field(None, description="Barotrauma contraindication")
    joint_musculoskeletal_pain: Optional[bool] = Field(None, description="Joint pain contraindication")
    joint_location: Optional[str] = Field(None, description="Target joint location")
    range_of_motion_percent: Optional[float] = Field(None, ge=0.0, le=100.0, description="ROM percentage")
    circumference_delta_cm: Optional[float] = Field(None, ge=0.0, description="Circumference swelling delta (cm)")
    pocus_effusion_detected: Optional[bool] = Field(None, description="POCUS effusion detection")
    spo2_percentage: Optional[float] = Field(None, ge=70.0, le=100.0, description="SpO2 percentage")
    respiratory_rate_bpm: Optional[int] = Field(None, ge=8, le=40, description="Respiratory rate (bpm)")
    perfusion_index: Optional[float] = Field(None, ge=0.0, le=20.0, description="Perfusion index")
    auto_submit: bool = Field(False, description="Whether to trigger automated form evaluation")
    summary: Optional[str] = Field(None, description="Verbal speech confirmation summary")


class BatchRecordFatigueVitalsPayload(BaseModel):
    sleep_hours_logged: Optional[float] = Field(None, ge=0.0, le=24.0, description="Logged rest duration (hrs)")
    sleep_quality_rating: Optional[int] = Field(None, ge=1, le=10, description="Perceived sleep quality (1-10)")
    subjective_fatigue: Optional[int] = Field(None, ge=1, le=10, description="Subjective fatigue level (1-10)")
    reaction_time_ms: Optional[int] = Field(None, ge=100, le=2000, description="Psychomotor reaction latency (ms)")
    auto_submit: bool = Field(False, description="Whether to trigger automated score calculation")
    summary: Optional[str] = Field(None, description="Verbal speech confirmation summary")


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

