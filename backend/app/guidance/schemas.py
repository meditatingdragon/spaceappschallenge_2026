from __future__ import annotations
from typing import List, Optional
from pydantic import BaseModel, Field


class MeasurementGuidanceStep(BaseModel):
    step_number: int = Field(..., ge=1, description="Sequential step index")
    title: str = Field(..., description="Short title of the procedural step")
    instruction: str = Field(..., description="Actionable clinical instruction")
    equipment_needed: List[str] = Field(default_factory=list, description="Tools or consumables required")
    anatomical_focus: str = Field(..., description="Target anatomical site")
    caution_note: Optional[str] = Field(default=None, description="Clinical safety precaution or FOD warning")
    timed_seconds: Optional[int] = Field(default=None, description="Countdown duration in seconds if timed")
    microgravity_technique: str = Field(..., description="Specific zero-gravity stabilization instruction")


class VitalGuidanceResponse(BaseModel):
    vital_type: str = Field(..., description="Canonical vital sign identifier")
    display_title: str = Field(..., description="Human-readable title")
    description: str = Field(..., description="Clinical context and purpose")
    target_hazard: str = Field(..., description="NASA Human Research Program hazard category")
    nominal_range_label: str = Field(..., description="Clinical reference baseline range")
    equipment_list: List[str] = Field(default_factory=list, description="Master inventory required")
    total_estimated_minutes: int = Field(..., ge=1, description="Estimated duration in minutes")
    steps: List[MeasurementGuidanceStep] = Field(..., description="Ordered procedural steps")
