from __future__ import annotations
from typing import Any, Dict, List, Literal, Optional, Union
from pydantic import BaseModel, ConfigDict, Field


class ScenarioMetadata(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    scenario_id: str = Field(..., description="Unique scenario identifier (e.g. SIM-EVA-FATIGUE-001)")
    scenario_name: str = Field(..., description="Human-readable title")
    description: str = Field(..., description="Operational and clinical narrative")
    mission_phase: str = Field(..., description="LEO_STATION, LUNAR_SURFACE, MARS_TRANSIT, etc.")
    target_hazard: str = Field(..., description="Primary NASA HRP Hazard (e.g. ISOLATION_CONFINEMENT)")
    clinical_category: str = Field(..., description="COGNITIVE_PERFORMANCE, ALTERED_GRAVITY, etc.")
    severity: Literal["NOMINAL", "ADVISORY", "ELEVATED", "CRITICAL"] = Field(..., description="Alert severity level")
    primary_astronaut: str = Field(..., description="Primary affected astronaut name")
    expected_score: float = Field(..., ge=0.0, le=100.0, description="Calculated assessment score")
    expected_status: Literal["READY", "CAUTION", "NOT_READY"] = Field(..., description="Readiness status")


class SeedMissionData(BaseModel):
    name: str = Field(..., min_length=2, max_length=120)
    phase: str = Field(..., min_length=2, max_length=64)
    duration_hours: int = Field(..., gt=0)
    comm_delay_sec: int = Field(default=0, ge=0)
    status: str = Field(default="ACTIVE")


class SeedMissionProfileData(BaseModel):
    eclss_description: str = Field(default="Standard ECLSS configuration")
    cabin_nominal_pressure_kpa: float = Field(default=101.3)
    o2_percentage: float = Field(default=20.9)
    co2_partial_pressure_mmhg: float = Field(default=2.5)
    cabin_temperature_celsius: float = Field(default=21.0)
    relative_humidity_percentage: float = Field(default=45.0)
    mission_locations: List[str] = Field(default_factory=lambda: ["LUNAR_SURFACE"])


class SeedSpaceEnvironmentData(BaseModel):
    surface_location_lat: Optional[float] = None
    surface_location_lon: Optional[float] = None
    surface_location_lng: Optional[float] = None
    surface_location_name: str = Field(default="Lunar South Pole / Shackleton")
    surface_temperature_kelvin: Optional[float] = None
    temperature_gradient_k_per_hr: Optional[float] = None
    ambient_temp_celsius_min: Optional[float] = None
    ambient_temp_celsius_max: Optional[float] = None
    thermal_gradient_celsius_per_hour: float = Field(default=0.0)
    micrometeoroid_flux_per_m2_year: float = Field(default=0.0)
    micrometeoroid_flux: float = Field(default=0.0)
    regolith_dust_hazard_index: float = Field(default=0.0, ge=0.0, le=100.0)
    dust_particulate_index: float = Field(default=0.0, ge=0.0, le=100.0)
    gcr_radiation_msv_per_day: float = Field(default=0.4, ge=0.0)
    cosmic_radiation_gcr_msv_day: float = Field(default=0.4, ge=0.0)
    fractional_gravity_g: float = Field(default=0.166, ge=0.0)
    gravity_profile_g: float = Field(default=0.166, ge=0.0)


class SeedMissionTaskData(BaseModel):
    task_id: Optional[str] = None
    task_name: Optional[str] = None
    title: Optional[str] = None
    description: Optional[str] = None
    order_index: int = Field(default=1, ge=0)
    estimated_duration_hours: float = Field(default=6.0, gt=0.0)
    assigned_role: Optional[str] = None
    assigned_roles: List[str] = Field(default_factory=list)
    priority: str = Field(default="HIGH")
    status: str = Field(default="PENDING")
    phase: str = Field(default="LUNAR_SURFACE")


class SeedScheduleEventData(BaseModel):
    event_id: Optional[str] = None
    event_name: Optional[str] = None
    title: Optional[str] = None
    description: Optional[str] = None
    event_type: str = Field(default="EVA")
    severity_risk_level: str = Field(default="ROUTINE")
    scheduled_met_hours: float = Field(..., ge=0.0)
    duration_hours: float = Field(default=6.0, gt=0.0)
    estimated_duration_hours: Optional[float] = None
    screening_required: bool = Field(default=True)
    requires_pre_objective_screening: Optional[bool] = None
    screening_lead_time_hours: float = Field(default=12.0, ge=0.0)
    pre_screening_lead_time_hours: Optional[float] = None


class SeedCrewMemberData(BaseModel):
    name: str
    callsign: str
    role: str
    baselines: Dict[str, Any] = Field(default_factory=dict)


class SeedAssessmentData(BaseModel):
    crew_member_name: Optional[str] = None
    assessment_type: Literal["EVA", "DAILY", "FATIGUE"]
    metrics: Dict[str, Any]
    score: float = Field(..., ge=0.0, le=100.0)
    status: Literal["READY", "CAUTION", "NOT_READY"]
    limiting_factors: List[str] = Field(default_factory=list)
    hrp_risk_tags: List[str] = Field(default_factory=list)
    submitted_at: Optional[str] = None


class SeedAlertData(BaseModel):
    severity: Literal["NOMINAL", "ADVISORY", "ELEVATED", "CRITICAL"]
    category: str
    message: str
    recommended_action: str
    acknowledged: bool = Field(default=False)
    crew_member_name: Optional[str] = None


class SeedNotificationData(BaseModel):
    title: str
    body: str
    channel: str = Field(default="UI")
    is_read: bool = Field(default=False)
    crew_member_name: Optional[str] = None


class SeedAssistantTurnData(BaseModel):
    role: str = Field(default="assistant")
    transcript: str
    tool_actions: Union[Dict[str, Any], List[Any]] = Field(default_factory=dict)
    crew_member_name: Optional[str] = None


class ScenarioManifest(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    metadata: ScenarioMetadata
    mission: SeedMissionData
    mission_profile: Optional[SeedMissionProfileData] = None
    space_environment: Optional[SeedSpaceEnvironmentData] = None
    mission_tasks: List[SeedMissionTaskData] = Field(default_factory=list)
    schedule_events: List[SeedScheduleEventData] = Field(default_factory=list)
    crew: Dict[str, Any] = Field(
        default_factory=lambda: {
            "name": "Artemis Expedition Unit Alpha",
            "callsign": "Valkyrie Lead",
            "mission_type": "SURFACE_EXPLORATION",
        }
    )
    crew_members: List[SeedCrewMemberData]
    assessments: List[SeedAssessmentData]
    alerts: List[SeedAlertData]
    notifications: List[SeedNotificationData] = Field(default_factory=list)
    assistant_turns: List[SeedAssistantTurnData] = Field(default_factory=list)
