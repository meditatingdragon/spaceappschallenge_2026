from __future__ import annotations
from typing import List, Optional
from uuid import UUID
from fastapi import APIRouter, Depends, Query, status
from sqlalchemy.ext.asyncio import AsyncSession
from app.core.database import get_db
from app.schemas.assessment import (
    AssessmentResponse,
    AssessmentSummary,
    DailyHealthInput,
    DailyHealthInputEnhanced,
    EVACheckInput,
    EVACheckInputEnhanced,
    FatigueCheckInput,
)
from app.services.assessment_service import (
    get_assessment_by_id,
    get_assessment_summary,
    list_assessments,
    submit_daily_health,
    submit_eva_assessment,
    submit_fatigue_assessment,
)

router = APIRouter(prefix="/api/assessments", tags=["Assessments"])


@router.post("/eva", response_model=AssessmentResponse, status_code=status.HTTP_201_CREATED)
async def api_submit_eva(
    payload: EVACheckInput,
    db: AsyncSession = Depends(get_db),
) -> AssessmentResponse:
    assessment = await submit_eva_assessment(db, payload)
    return AssessmentResponse.model_validate(assessment)


@router.post("/daily", response_model=AssessmentResponse, status_code=status.HTTP_201_CREATED)
async def api_submit_daily(
    payload: DailyHealthInput,
    db: AsyncSession = Depends(get_db),
) -> AssessmentResponse:
    assessment = await submit_daily_health(db, payload)
    return AssessmentResponse.model_validate(assessment)


@router.post("/fatigue", response_model=AssessmentResponse, status_code=status.HTTP_201_CREATED)
async def api_submit_fatigue(
    payload: FatigueCheckInput,
    db: AsyncSession = Depends(get_db),
) -> AssessmentResponse:
    assessment = await submit_fatigue_assessment(db, payload)
    return AssessmentResponse.model_validate(assessment)


@router.get("", response_model=List[AssessmentResponse], status_code=status.HTTP_200_OK)
async def api_list_assessments(
    crew_member_id: Optional[UUID] = Query(None),
    mission_id: Optional[UUID] = Query(None),
    assessment_type: Optional[str] = Query(None, alias="type"),
    limit: int = Query(100, ge=1, le=500),
    offset: int = Query(0, ge=0),
    db: AsyncSession = Depends(get_db),
) -> List[AssessmentResponse]:
    assessments = await list_assessments(
        db,
        crew_member_id=crew_member_id,
        mission_id=mission_id,
        assessment_type=assessment_type,
        limit=limit,
        offset=offset,
    )
    return [AssessmentResponse.model_validate(a) for a in assessments]


@router.get("/{assessment_id}", response_model=AssessmentResponse, status_code=status.HTTP_200_OK)
async def api_get_assessment(
    assessment_id: UUID,
    db: AsyncSession = Depends(get_db),
) -> AssessmentResponse:
    assessment = await get_assessment_by_id(db, assessment_id)
    return AssessmentResponse.model_validate(assessment)


@router.get("/summary/{crew_member_id}", response_model=AssessmentSummary, status_code=status.HTTP_200_OK)
async def api_get_assessment_summary(
    crew_member_id: UUID,
    db: AsyncSession = Depends(get_db),
) -> AssessmentSummary:
    return await get_assessment_summary(db, crew_member_id)

