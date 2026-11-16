from __future__ import annotations
from typing import List, Optional
from uuid import UUID
from fastapi import HTTPException, status
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from app.models.assessment import HealthAssessment
from app.models.roster import CrewMember, Mission
from app.schemas.assessment import (
    EVACheckInput,
    DailyHealthInput,
    FatigueCheckInput,
    AssessmentType,
    AssessmentSummary,
    AssessmentResponse,
)
from app.scoring.eva_engine import evaluate_eva_readiness
from app.scoring.daily_engine import evaluate_daily_health
from app.scoring.fatigue_engine import evaluate_fatigue_readiness, generate_fatigue_recommendations
from app.services.alert_service import process_assessment_alerts
from app.services.roster_service import get_crew_member_by_id, get_mission_by_id


async def submit_eva_assessment(
    db: AsyncSession, payload: EVACheckInput
) -> HealthAssessment:
    member = await get_crew_member_by_id(db, payload.crew_member_id)
    await get_mission_by_id(db, payload.mission_id)

    score, readiness_status, limiting_factors, hrp_tags = evaluate_eva_readiness(payload)

    assessment = HealthAssessment(
        crew_member_id=payload.crew_member_id,
        mission_id=payload.mission_id,
        assessment_type=AssessmentType.EVA.value,
        metrics=payload.model_dump(mode="json"),
        score=score,
        status=readiness_status.value,
        limiting_factors=limiting_factors,
        hrp_risk_tags=hrp_tags,
    )
    db.add(assessment)
    await db.commit()
    await db.refresh(assessment)

    # Process alerts and notifications
    await process_assessment_alerts(db, assessment, member.baselines)
    return assessment


async def submit_daily_health(
    db: AsyncSession, payload: DailyHealthInput
) -> HealthAssessment:
    member = await get_crew_member_by_id(db, payload.crew_member_id)
    await get_mission_by_id(db, payload.mission_id)

    score, readiness_status, limiting_factors, hrp_tags = evaluate_daily_health(
        payload, member.baselines
    )

    assessment = HealthAssessment(
        crew_member_id=payload.crew_member_id,
        mission_id=payload.mission_id,
        assessment_type=AssessmentType.DAILY.value,
        metrics=payload.model_dump(mode="json"),
        score=score,
        status=readiness_status.value,
        limiting_factors=limiting_factors,
        hrp_risk_tags=hrp_tags,
    )
    db.add(assessment)
    await db.commit()
    await db.refresh(assessment)

    # Process alerts and notifications
    await process_assessment_alerts(db, assessment, member.baselines)
    return assessment


async def submit_fatigue_assessment(
    db: AsyncSession, payload: FatigueCheckInput
) -> HealthAssessment:
    member = await get_crew_member_by_id(db, payload.crew_member_id)
    await get_mission_by_id(db, payload.mission_id)

    score, readiness_status, limiting_factors, hrp_tags = evaluate_fatigue_readiness(
        payload, member.baselines
    )

    recommendations = generate_fatigue_recommendations(
        readiness_status, limiting_factors, payload, member.baselines
    )

    metrics_dump = payload.model_dump(mode="json")
    if recommendations:
        metrics_dump["recommendations"] = recommendations

    assessment = HealthAssessment(
        crew_member_id=payload.crew_member_id,
        mission_id=payload.mission_id,
        assessment_type=AssessmentType.FATIGUE.value,
        metrics=metrics_dump,
        score=score,
        status=readiness_status.value,
        limiting_factors=limiting_factors,
        hrp_risk_tags=hrp_tags,
    )
    db.add(assessment)
    await db.commit()
    await db.refresh(assessment)

    # Process alerts and notifications
    await process_assessment_alerts(db, assessment, member.baselines)
    return assessment


async def list_assessments(
    db: AsyncSession,
    crew_member_id: Optional[UUID] = None,
    mission_id: Optional[UUID] = None,
    assessment_type: Optional[str] = None,
    limit: int = 100,
    offset: int = 0,
) -> List[HealthAssessment]:
    query = select(HealthAssessment).order_by(HealthAssessment.submitted_at.desc())
    if crew_member_id:
        query = query.where(HealthAssessment.crew_member_id == crew_member_id)
    if mission_id:
        query = query.where(HealthAssessment.mission_id == mission_id)
    if assessment_type:
        query = query.where(HealthAssessment.assessment_type == assessment_type)

    query = query.offset(offset).limit(limit)
    result = await db.execute(query)
    return list(result.scalars().all())


async def get_assessment_by_id(db: AsyncSession, assessment_id: UUID) -> HealthAssessment:
    assessment = await db.get(HealthAssessment, assessment_id)
    if not assessment:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Health assessment with ID {assessment_id} not found",
        )
    return assessment


async def get_assessment_summary(
    db: AsyncSession, crew_member_id: UUID
) -> AssessmentSummary:
    await get_crew_member_by_id(db, crew_member_id)

    query = (
        select(HealthAssessment)
        .where(HealthAssessment.crew_member_id == crew_member_id)
        .order_by(HealthAssessment.submitted_at.desc())
    )
    result = await db.execute(query)
    assessments = list(result.scalars().all())

    latest_eva = next((a for a in assessments if a.assessment_type == AssessmentType.EVA.value), None)
    latest_daily = next((a for a in assessments if a.assessment_type == AssessmentType.DAILY.value), None)
    latest_fatigue = next((a for a in assessments if a.assessment_type == AssessmentType.FATIGUE.value), None)

    # Determine overall status
    if any(
        a and a.status in ("NOT_READY", "CRITICAL")
        for a in (latest_eva, latest_daily, latest_fatigue)
    ):
        overall = "CRITICAL"
    elif any(
        a and a.status in ("CAUTION", "ADVISORY")
        for a in (latest_eva, latest_daily, latest_fatigue)
    ):
        overall = "ADVISORY"
    else:
        overall = "NOMINAL"

    return AssessmentSummary(
        crew_member_id=crew_member_id,
        latest_eva=AssessmentResponse.model_validate(latest_eva) if latest_eva else None,
        latest_daily=AssessmentResponse.model_validate(latest_daily) if latest_daily else None,
        latest_fatigue=AssessmentResponse.model_validate(latest_fatigue) if latest_fatigue else None,
        overall_status=overall,
    )

