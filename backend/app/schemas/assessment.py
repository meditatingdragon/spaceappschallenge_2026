from __future__ import annotations
from datetime import datetime
from enum import Enum
from typing import Any, Dict, List, Optional
from uuid import UUID
from pydantic import BaseModel, ConfigDict, Field, computed_field
from app.schemas.roster import PresetVitals, TelemetryPresetResponse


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


class SecondaryOcularVitals(BaseModel):
    iop_right_eye_mmhg: float = Field(..., ge=5.0, le=50.0, description="Right eye IOP in mmHg")
    iop_left_eye_mmhg: float = Field(..., ge=5.0, le=50.0, description="Left eye IOP in mmHg")
    near_acuity_logmar: Optional[float] = Field(default=0.0, description="Near visual acuity score")
    amsler_grid_scotoma: bool = Field(default=False, description="Scotoma/distortion on Amsler grid")


class SecondaryRespiratoryVitals(BaseModel):
    spo2_percentage: float = Field(..., ge=70.0, le=100.0, description="Blood oxygen saturation %")
    respiratory_rate_bpm: int = Field(..., ge=6, le=45, description="Breaths per minute")
    perfusion_index: Optional[float] = Field(default=None, ge=0.0, le=20.0, description="Perfusion index %")


class SecondaryOrthostaticVitals(BaseModel):
    supine_systolic_bp: int = Field(..., ge=70, le=220)
    supine_diastolic_bp: int = Field(..., ge=40, le=140)
    supine_heart_rate: int = Field(..., ge=35, le=180)
    standing_systolic_bp: int = Field(..., ge=70, le=220)
    standing_diastolic_bp: int = Field(..., ge=40, le=140)
    standing_heart_rate: int = Field(..., ge=35, le=220)
    delta_heart_rate: Optional[int] = Field(default=None)
    delta_systolic_bp: Optional[int] = Field(default=None)


class SecondaryJointVitals(BaseModel):
    joint_location: str = Field(..., description="Anatomical joint location")
    range_of_motion_percent: float = Field(..., ge=0.0, le=100.0, description="Flexion/extension percentage")
    circumference_delta_cm: float = Field(default=0.0, ge=0.0, description="Circumference swelling delta in cm")
    pocus_effusion_detected: bool = Field(default=False, description="Point-of-care ultrasound effusion detection")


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
    joint_vitals: Optional[SecondaryJointVitals] = None
    respiratory_vitals: Optional[SecondaryRespiratoryVitals] = None


EVACheckInputEnhanced = EVACheckInput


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
    symptoms: List[str] = Field(default_factory=list)
    anatomical_regions_flagged: List[str] = Field(default_factory=list)

    # Optional dynamic secondary protocols
    ocular_vitals: Optional[SecondaryOcularVitals] = None
    respiratory_vitals: Optional[SecondaryRespiratoryVitals] = None
    orthostatic_vitals: Optional[SecondaryOrthostaticVitals] = None
    joint_vitals: Optional[SecondaryJointVitals] = None


DailyHealthInputEnhanced = DailyHealthInput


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

    @computed_field
    @property
    def recommendations(self) -> List[str]:
        if isinstance(self.metrics, dict) and "recommendations" in self.metrics:
            return list(self.metrics["recommendations"])
        return []


class AssessmentSummary(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    crew_member_id: UUID
    latest_eva: Optional[AssessmentResponse] = None
    latest_daily: Optional[AssessmentResponse] = None
    latest_fatigue: Optional[AssessmentResponse] = None
    overall_status: str

