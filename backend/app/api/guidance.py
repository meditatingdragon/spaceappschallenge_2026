from __future__ import annotations
from typing import List
from fastapi import APIRouter, HTTPException, status
from app.guidance.library import get_guidance_for_vital, list_all_guidance
from app.guidance.schemas import VitalGuidanceResponse

router = APIRouter(prefix="/api/assessments/guidance", tags=["Clinical Guidance"])


@router.get("", response_model=List[VitalGuidanceResponse], status_code=status.HTTP_200_OK)
async def api_list_vital_guidance() -> List[VitalGuidanceResponse]:
    """Retrieve procedural guidance profiles for all supported vital types."""
    return list_all_guidance()


@router.get("/{vital_type}", response_model=VitalGuidanceResponse, status_code=status.HTTP_200_OK)
async def api_get_vital_guidance(vital_type: str) -> VitalGuidanceResponse:
    """Retrieve structured clinical procedural steps and microgravity technique for a specific vital type."""
    guidance = get_guidance_for_vital(vital_type)
    if not guidance:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Guidance profile for vital '{vital_type}' not found.",
        )
    return guidance
