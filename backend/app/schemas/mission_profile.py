from __future__ import annotations
from datetime import datetime
from typing import List, Optional
from uuid import UUID
from pydantic import BaseModel, ConfigDict, Field


class SpaceEnvironmentCreate(BaseModel):
    surface_location_lat: Optional[float] = Field(None, ge=-90.0, le=90.0)
    surface_location_lon: Optional[float] = Field(None, ge=-180.0, le=180.0)
    surface_location_name: str = Field(..., min_length=2, max_length=150)
    surface_temperature_kelvin: float = Field(..., gt=0.0, description="Temperature in Kelvin")
    temperature_gradient_k_per_hr: float = Field(..., description="Hourly thermal gradient K/hr")
    micrometeoroid_flux: float = Field(..., ge=0.0, description="Impact flux per m2/day")
    dust_particulate_index: float = Field(..., ge=0.0, le=100.0, description="Dust hazard index (0-100)")
    cosmic_radiation_gcr_msv_day: float = Field(..., ge=0.0, description="Baseline GCR radiation in mSv/day")
    gravity_profile_g: float = Field(..., ge=0.0, le=2.0, description="Gravity fraction of 1g")


class SpaceEnvironmentResponse(SpaceEnvironmentCreate):
    id: UUID
    profile_id: UUID
    created_at: datetime
    model_config = ConfigDict(from_attributes=True)


class ECLSSProfileCreate(BaseModel):
    eclss_description: str = Field(..., min_length=5, max_length=2000)
    mission_locations: List[str] = Field(..., min_length=1)
    cabin_nominal_pressure_kpa: float = Field(101.3, gt=0.0)
    o2_percentage: float = Field(21.0, ge=10.0, le=100.0)
    co2_partial_pressure_mmhg: float = Field(2.5, ge=0.0)
    cabin_temperature_celsius: float = Field(21.0, ge=-20.0, le=50.0)
    relative_humidity_percentage: float = Field(45.0, ge=0.0, le=100.0)


class MissionTaskCreate(BaseModel):
    task_id: str = Field(..., min_length=2, max_length=32)
    title: str = Field(..., min_length=2, max_length=150)
    description: Optional[str] = None
    priority: str = Field("MEDIUM", pattern="^(LOW|MEDIUM|HIGH|CRITICAL)$")
    estimated_duration_hours: float = Field(..., gt=0.0)
    assigned_roles: List[str] = Field(default_factory=list)
    phase: str = Field(..., min_length=2, max_length=64)
    order_index: int = Field(0, ge=0)


class MissionTaskResponse(MissionTaskCreate):
    id: UUID
    profile_id: UUID
    created_at: datetime
    model_config = ConfigDict(from_attributes=True)


class ScheduleEventCreate(BaseModel):
    event_id: str = Field(..., min_length=2, max_length=32)
    title: str = Field(..., min_length=2, max_length=150)
    description: Optional[str] = None
    event_type: str = Field(
        ...,
        pattern="^(EVA|DOCKING|ORBITAL_MANEUVER|HABITATION_MAINTENANCE|RESEARCH_EXPERIMENT|CREW_REST_CYCLE)$",
    )
    severity_risk_level: str = Field("ROUTINE", pattern="^(ROUTINE|ELEVATED|HAZARDOUS)$")
    scheduled_met_hours: float = Field(..., ge=0.0)
    estimated_duration_hours: float = Field(..., gt=0.0)
    requires_pre_objective_screening: bool = False
    pre_screening_lead_time_hours: float = Field(24.0, ge=0.0)


class ScheduleEventResponse(ScheduleEventCreate):
    id: UUID
    profile_id: UUID
    created_at: datetime
    model_config = ConfigDict(from_attributes=True)


class MissionProfileUpdateSchema(BaseModel):
    duration_hours: Optional[int] = Field(None, ge=1, le=87600)
    space_environment: Optional[SpaceEnvironmentCreate] = None
    eclss: Optional[ECLSSProfileCreate] = None


class MissionCreateWithProfileRequest(BaseModel):
    name: str = Field(..., min_length=2, max_length=120)
    phase: str = Field(..., min_length=2, max_length=64)
    duration_hours: int = Field(..., ge=1, le=87600)
    comm_delay_sec: int = Field(0, ge=0)
    space_environment: Optional[SpaceEnvironmentCreate] = None
    tasks: List[MissionTaskCreate] = Field(default_factory=list)
    schedule_events: List[ScheduleEventCreate] = Field(default_factory=list)
    eclss: Optional[ECLSSProfileCreate] = None


class MissionProfileResponse(BaseModel):
    id: UUID
    mission_id: UUID
    eclss_description: str
    mission_locations: List[str]
    cabin_nominal_pressure_kpa: float
    o2_percentage: float
    co2_partial_pressure_mmhg: float
    cabin_temperature_celsius: float
    relative_humidity_percentage: float
    duration_hours: int
    duration_days: int
    space_environment: Optional[SpaceEnvironmentResponse] = None
    tasks: List[MissionTaskResponse] = Field(default_factory=list)
    schedule_events: List[ScheduleEventResponse] = Field(default_factory=list)
    tasks_count: int = 0
    schedule_events_count: int = 0
    created_at: datetime
    updated_at: datetime
    model_config = ConfigDict(from_attributes=True)


class TaskReorderItem(BaseModel):
    task_id: str
    order_index: int


class TaskBulkUpdateRequest(BaseModel):
    tasks: List[MissionTaskCreate]


class METEvaluationRequest(BaseModel):
    current_met_hours: float = Field(..., ge=0.0)


class ScreeningEvaluationResult(BaseModel):
    mission_id: UUID
    evaluated_events: int
    triggered_notifications: int
    notifications_created: List[UUID]
