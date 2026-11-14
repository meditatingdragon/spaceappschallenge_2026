from __future__ import annotations
from typing import List, Optional
from uuid import UUID
from pydantic import BaseModel, Field


class ScenarioSummaryResponse(BaseModel):
    scenario_id: str
    scenario_name: str
    description: str
    mission_phase: str
    target_hazard: str
    clinical_category: str
    severity: str
    primary_astronaut: str
    expected_score: float
    expected_status: str


class ScenarioApplyOptions(BaseModel):
    reset_existing: bool = Field(default=False, description="Whether to clear existing mission records before applying")
    activate_mission: bool = Field(default=True, description="Sets mission status to ACTIVE")


class ScenarioApplyResponse(BaseModel):
    success: bool
    scenario_id: str
    mission_id: UUID
    crew_id: UUID
    crew_member_ids: List[UUID]
    assessment_ids: List[UUID]
    alert_ids: List[UUID]
    notification_ids: List[UUID]
    assistant_turn_id: Optional[UUID] = None
    message: str


class ScenarioResetResponse(BaseModel):
    success: bool
    cleared_scenarios_count: int
    message: str
