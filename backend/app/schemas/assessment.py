from __future__ import annotations
from datetime import datetime
from enum import Enum
from typing import Any, Dict, List, Optional
from uuid import UUID
from pydantic import BaseModel, ConfigDict, Field


class AssessmentType(str, Enum):
    DAILY = "DAILY"
    EVA = "EVA"
    FATIGUE = "FATIGUE"


class ReadinessStatus(str, Enum):
    READY = "READY"
    CAUTION = "CAUTION"
    NOT_READY = "NOT_READY"
    NOMINAL = "NOMINAL"
    ADVISORY = "ADVISORY"
    CRITICAL = "CRITICAL"


class EVACheckInput(BaseModel):
    crew_member_id: UUID
    mission_id: UUID
    systolic_bp: int = Field(..., ge=70, le=220)
    diastolic_bp: int = Field(..., ge=40, le=140)
    heart_rate: int = Field(..., ge=35, le=180)
    sleep_last_24h: float = Field(..., ge=0.0, le=24.0)
    sleep_last_48h: float = Field(..., ge=0.0, le=48.0)
    recent_radiation_msv: float = Field(default=0.0, ge=0.0)
    joint_musculoskeletal_pain: bool = False
    ear_fullness_sinus_block: bool = False


class DailyHealthInput(BaseModel):
    crew_member_id: UUID
    mission_id: UUID
    systolic_bp: int = Field(..., ge=70, le=220)
    diastolic_bp: int = Field(..., ge=40, le=140)
    heart_rate: int = Field(..., ge=35, le=180)
    blood_glucose: float = Field(..., ge=40.0, le=400.0)
    body_temperature: float = Field(..., ge=34.0, le=42.0)
    sleep_hours: float = Field(..., ge=0.0, le=24.0)
    mood_score: int = Field(..., ge=1, le=10)
    symptoms: List[str] = []


class FatigueCheckInput(BaseModel):
    crew_member_id: UUID
    mission_id: UUID
    sleep_hours_logged: float = Field(..., ge=0.0, le=24.0)
    sleep_quality_rating: int = Field(..., ge=1, le=10)
    subjective_fatigue: int = Field(..., ge=1, le=10)
    reaction_time_ms: Optional[int] = Field(default=None, ge=100, le=2000)


class AssessmentResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: UUID
    crew_member_id: UUID
    mission_id: UUID
    assessment_type: AssessmentType
    metrics: Dict[str, Any]
    score: float
    status: ReadinessStatus
    limiting_factors: List[str]
    hrp_risk_tags: List[str]
    submitted_at: datetime


class AssessmentSummary(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    crew_member_id: UUID
    latest_eva: Optional[AssessmentResponse] = None
    latest_daily: Optional[AssessmentResponse] = None
    latest_fatigue: Optional[AssessmentResponse] = None
    overall_status: str

