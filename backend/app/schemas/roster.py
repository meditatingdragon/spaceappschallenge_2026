from __future__ import annotations
from datetime import datetime, timezone
from enum import Enum
from typing import Any, Optional
from uuid import UUID
from pydantic import BaseModel, ConfigDict, Field, computed_field, field_validator


class MissionStatus(str, Enum):
    PLANNED = "PLANNED"
    ACTIVE = "ACTIVE"
    COMPLETED = "COMPLETED"


class MissionPhase(str, Enum):
    LEO_STATION = "LEO_STATION"
    LUNAR_ORBIT = "LUNAR_ORBIT"
    LUNAR_SURFACE = "LUNAR_SURFACE"
    MARS_TRANSIT = "MARS_TRANSIT"
    MARS_SURFACE = "MARS_SURFACE"


class CrewMemberRole(str, Enum):
    COMMANDER = "COMMANDER"
    PILOT = "PILOT"
    FLIGHT_ENGINEER = "FLIGHT_ENGINEER"
    MISSION_SPECIALIST = "MISSION_SPECIALIST"
    PAYLOAD_SPECIALIST = "PAYLOAD_SPECIALIST"


ROLE_NORMALIZATION_MAP = {
    "COMMANDER": CrewMemberRole.COMMANDER,
    "PILOT": CrewMemberRole.PILOT,
    "FLIGHT_ENGINEER": CrewMemberRole.FLIGHT_ENGINEER,
    "FLIGHT ENGINEER": CrewMemberRole.FLIGHT_ENGINEER,
    "MISSION_SPECIALIST": CrewMemberRole.MISSION_SPECIALIST,
    "MISSION SPECIALIST": CrewMemberRole.MISSION_SPECIALIST,
    "SCIENCE_SPECIALIST": CrewMemberRole.MISSION_SPECIALIST,
    "SCIENCE SPECIALIST": CrewMemberRole.MISSION_SPECIALIST,
    "PAYLOAD_SPECIALIST": CrewMemberRole.PAYLOAD_SPECIALIST,
    "PAYLOAD SPECIALIST": CrewMemberRole.PAYLOAD_SPECIALIST,
}


def normalize_crew_role(v: Any) -> Any:
    if isinstance(v, CrewMemberRole):
        return v
    if isinstance(v, str):
        cleaned = v.strip().upper().replace("-", "_")
        if cleaned in ROLE_NORMALIZATION_MAP:
            return ROLE_NORMALIZATION_MAP[cleaned]
        under_cleaned = cleaned.replace(" ", "_")
        if under_cleaned in ROLE_NORMALIZATION_MAP:
            return ROLE_NORMALIZATION_MAP[under_cleaned]
        for role in CrewMemberRole:
            if role.value == under_cleaned:
                return role
    return v


class BaselinesSchema(BaseModel):
    model_config = ConfigDict(extra="ignore")
    resting_heart_rate: int = Field(..., ge=30, le=160)
    blood_pressure_systolic: int = Field(..., ge=70, le=220)
    blood_pressure_diastolic: int = Field(..., ge=40, le=140)
    target_sleep_hours: float = Field(..., ge=4.0, le=12.0)


# Request Models
class MissionCreate(BaseModel):
    name: str = Field(..., min_length=2, max_length=255)
    phase: MissionPhase
    duration_days: int = Field(..., ge=1, le=2000)
    duration_hours: Optional[int] = Field(None, ge=1, le=48000)
    comm_delay_sec: int = Field(default=0, ge=0, le=3600)
    status: MissionStatus = MissionStatus.PLANNED
    launch_time: Optional[datetime] = None
    end_time: Optional[datetime] = None
    simulated_met_seconds: Optional[int] = Field(None, ge=0)


class MissionPatch(BaseModel):
    name: Optional[str] = Field(None, min_length=2, max_length=255)
    phase: Optional[MissionPhase] = None
    duration_days: Optional[int] = Field(None, ge=1, le=2000)
    duration_hours: Optional[int] = Field(None, ge=1, le=48000)
    comm_delay_sec: Optional[int] = Field(None, ge=0, le=3600)
    status: Optional[MissionStatus] = None
    launch_time: Optional[datetime] = None
    end_time: Optional[datetime] = None
    simulated_met_seconds: Optional[int] = Field(None, ge=0)


class CrewCreate(BaseModel):
    name: str = Field(..., min_length=2, max_length=255)
    callsign: str = Field(..., min_length=2, max_length=50)
    mission_type: str = Field(..., max_length=50)
    mission_id: Optional[UUID] = None


class CrewMemberCreate(BaseModel):
    name: str = Field(..., min_length=2, max_length=255)
    callsign: str = Field(..., min_length=2, max_length=50)
    role: CrewMemberRole
    crew_id: Optional[UUID] = None
    baselines: BaselinesSchema

    @field_validator("role", mode="before")
    @classmethod
    def validate_role(cls, v: Any) -> Any:
        return normalize_crew_role(v)


# Response Models
class CrewMemberRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: UUID
    crew_id: Optional[UUID] = None
    name: str
    callsign: str
    role: CrewMemberRole
    baselines: BaselinesSchema
    created_at: datetime

    @field_validator("role", mode="before")
    @classmethod
    def validate_role(cls, v: Any) -> Any:
        return normalize_crew_role(v)


class CrewRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: UUID
    mission_id: Optional[UUID] = None
    name: str
    callsign: str
    mission_type: str
    created_at: datetime
    members: list[CrewMemberRead] = []


from app.schemas.mission_profile import MissionProfileResponse


class MissionRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: UUID
    name: str
    phase: str
    duration_days: int
    duration_hours: Optional[int] = None
    comm_delay_sec: int
    status: str
    launch_time: Optional[datetime] = None
    end_time: Optional[datetime] = None
    simulated_met_seconds: Optional[int] = None
    created_at: datetime
    crews: list[CrewRead] = []
    profile: Optional[MissionProfileResponse] = None

    @computed_field
    def computed_met_seconds(self) -> int:
        if self.simulated_met_seconds is not None:
            return self.simulated_met_seconds
        if self.status == "ACTIVE" and self.launch_time:
            now = datetime.now(timezone.utc)
            delta = (now - self.launch_time).total_seconds()
            return max(0, int(delta))
        if self.status == "COMPLETED":
            return (self.duration_days or 1) * 86400
        return 0


class MissionReadWithProfile(MissionRead):
    pass


class AstronautTelemetrySummary(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    crew_member_id: UUID
    name: str
    callsign: str
    role: CrewMemberRole
    crew_name: str
    health_status: str  # NOMINAL, ADVISORY, ELEVATED, CRITICAL
    eva_status: str     # READY, CAUTION, NOT_READY
    fatigue_score: float
    latest_hr: int
    latest_systolic_bp: int
    latest_diastolic_bp: int
    daily_assessment_completed: bool
    sync_status: Optional[str] = "ONLINE"
    latest_sleep_hours: Optional[float] = None

    @field_validator("role", mode="before")
    @classmethod
    def validate_role(cls, v: Any) -> Any:
        return normalize_crew_role(v)


class PresetVitals(BaseModel):
    model_config = ConfigDict(extra="ignore")
    heart_rate: int = Field(65, ge=30, le=180, description="Resting heart rate in bpm")
    systolic_bp: int = Field(120, ge=70, le=220, description="Systolic blood pressure in mmHg")
    diastolic_bp: int = Field(80, ge=40, le=140, description="Diastolic blood pressure in mmHg")
    body_temperature: float = Field(36.8, ge=35.0, le=42.0, description="Core body temperature in °C")
    blood_glucose: int = Field(95, ge=50, le=300, description="Fasting blood glucose in mg/dL")
    sleep_hours: float = Field(8.0, ge=4.0, le=12.0, description="Target sleep duration in hours")
    mood_score: int = Field(8, ge=1, le=10, description="Nominal mood score out of 10")


class TelemetryPresetResponse(BaseModel):
    crew_member_id: str
    crew_member_name: str
    preset_vitals: PresetVitals
    source: str = "ASTRONAUT_BASELINE_TELEMETRY"


