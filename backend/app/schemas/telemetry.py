from __future__ import annotations
from datetime import datetime
from enum import Enum
from typing import List, Optional
from uuid import UUID
from pydantic import BaseModel, ConfigDict, Field


class EstimatedState(str, Enum):
    AWAKE = "AWAKE"
    RESTING = "RESTING"
    NREM_SLEEP = "NREM_SLEEP"
    REM_SLEEP = "REM_SLEEP"


class SyncStatus(str, Enum):
    ONLINE = "ONLINE"
    CACHED_SYNC = "CACHED_SYNC"
    CACHED_OFFLINE = "CACHED_OFFLINE"


class ActigraphyPacketCreate(BaseModel):
    timestamp_met: float = Field(..., ge=0.0, description="Mission Elapsed Time in hours")
    recorded_at: datetime
    sampling_interval_min: int = Field(15, ge=5, le=30)
    activity_count: int = Field(..., ge=0, description="Tri-axial vector magnitude count")
    estimated_state: EstimatedState
    heart_rate_bpm: Optional[int] = Field(None, ge=30, le=220)
    heart_rate_variability_ms: Optional[float] = Field(None, ge=5.0, le=250.0)
    skin_temperature_celsius: Optional[float] = Field(None, ge=30.0, le=43.0)
    micro_arousal_detected: bool = False
    sync_status: SyncStatus = SyncStatus.ONLINE


class ActigraphyBatchIngestRequest(BaseModel):
    crew_member_id: UUID
    mission_id: UUID
    packets: List[ActigraphyPacketCreate] = Field(..., min_length=1)


class ActigraphyTelemetryResponse(ActigraphyPacketCreate):
    id: UUID
    crew_member_id: UUID
    mission_id: UUID
    model_config = ConfigDict(from_attributes=True)


class SleepEpochSummaryResponse(BaseModel):
    id: UUID
    crew_member_id: UUID
    mission_id: UUID
    sleep_window_start_met: float
    sleep_window_end_met: float
    total_sleep_hours: float
    nrem_hours: float
    rem_hours: float
    efficiency_percentage: float
    latency_to_sleep_min: int
    total_micro_arousals: int
    circadian_phase_shift_hours: float
    created_at: datetime
    model_config = ConfigDict(from_attributes=True)


class IngestResultResponse(BaseModel):
    ingested_count: int
    sleep_epochs_generated: int
    alerts_triggered: int
    notifications_created: int


class SimulateTelemetryRequest(BaseModel):
    crew_member_id: UUID
    mission_id: UUID
    duration_hours: float = Field(24.0, ge=1.0, le=168.0)
    scenario_profile: str = Field(
        "NOMINAL_CIRCADIAN",
        pattern="^(NOMINAL_CIRCADIAN|ACUTE_SLEEP_DEBT|PRE_EVA_RESTLESS|CO2_INDUCED_AROUSAL)$",
    )


class SimulationResultResponse(BaseModel):
    crew_member_id: UUID
    mission_id: UUID
    scenario_profile: str
    packets_generated: int
    sleep_epochs_generated: int
    alerts_triggered: int
