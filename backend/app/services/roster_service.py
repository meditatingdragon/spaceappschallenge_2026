from __future__ import annotations
from datetime import datetime, timezone, timedelta
from typing import List, Optional
from uuid import UUID
from fastapi import HTTPException, status
from sqlalchemy import select, update
from sqlalchemy.ext.asyncio import AsyncSession
from app.models.roster import Mission, Crew, CrewMember
from app.models.assessment import HealthAssessment
from app.models.telemetry import ActigraphyTelemetry, SleepEpochSummary
from app.schemas.roster import (
    MissionCreate,
    MissionPatch,
    CrewCreate,
    CrewMemberCreate,
    AstronautTelemetrySummary,
    CrewMemberRole,
    PresetVitals,
    TelemetryPresetResponse,
)


# Mission operations
async def create_mission(db: AsyncSession, payload: MissionCreate) -> Mission:
    mission = Mission(
        name=payload.name,
        phase=payload.phase.value,
        duration_days=payload.duration_days,
        duration_hours=payload.duration_hours,
        comm_delay_sec=payload.comm_delay_sec,
        status=payload.status.value,
        launch_time=payload.launch_time,
        end_time=payload.end_time,
        simulated_met_seconds=payload.simulated_met_seconds,
    )
    db.add(mission)
    await db.commit()
    await db.refresh(mission)
    return mission


async def list_missions(db: AsyncSession) -> List[Mission]:
    result = await db.execute(select(Mission).order_by(Mission.created_at.desc()))
    return list(result.scalars().all())


async def get_mission_by_id(db: AsyncSession, mission_id: UUID) -> Mission:
    mission = await db.get(Mission, mission_id)
    if not mission:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Mission with ID {mission_id} not found",
        )
    return mission


async def patch_mission(db: AsyncSession, mission_id: UUID, payload: MissionPatch) -> Mission:
    mission = await get_mission_by_id(db, mission_id)
    update_data = payload.model_dump(exclude_unset=True)
    for key, val in update_data.items():
        if val is not None:
            if hasattr(val, "value"):
                setattr(mission, key, val.value)
            else:
                setattr(mission, key, val)
    await db.commit()
    await db.refresh(mission)
    return mission


# Crew operations
async def create_crew(db: AsyncSession, payload: CrewCreate) -> Crew:
    if payload.mission_id:
        await get_mission_by_id(db, payload.mission_id)
    crew = Crew(
        name=payload.name,
        callsign=payload.callsign,
        mission_type=payload.mission_type,
        mission_id=payload.mission_id,
    )
    db.add(crew)
    await db.commit()
    await db.refresh(crew)
    return crew


async def list_crews(db: AsyncSession, mission_id: Optional[UUID] = None) -> List[Crew]:
    query = select(Crew).order_by(Crew.created_at.desc())
    if mission_id:
        query = query.where(Crew.mission_id == mission_id)
    result = await db.execute(query)
    return list(result.scalars().all())


async def get_crew_by_id(db: AsyncSession, crew_id: UUID) -> Crew:
    crew = await db.get(Crew, crew_id)
    if not crew:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Crew with ID {crew_id} not found",
        )
    return crew


async def assign_crew_to_mission(db: AsyncSession, crew_id: UUID, mission_id: UUID) -> Crew:
    crew = await get_crew_by_id(db, crew_id)
    await get_mission_by_id(db, mission_id)
    crew.mission_id = mission_id
    await db.commit()
    await db.refresh(crew)
    return crew


# CrewMember operations
async def create_crew_member(db: AsyncSession, payload: CrewMemberCreate) -> CrewMember:
    if payload.crew_id:
        await get_crew_by_id(db, payload.crew_id)
    member = CrewMember(
        name=payload.name,
        callsign=payload.callsign,
        role=payload.role.value,
        crew_id=payload.crew_id,
        baselines=payload.baselines.model_dump(),
    )
    db.add(member)
    await db.commit()
    await db.refresh(member)
    return member


async def list_crew_members(db: AsyncSession, crew_id: Optional[UUID] = None) -> List[CrewMember]:
    query = select(CrewMember).order_by(CrewMember.created_at.desc())
    if crew_id:
        query = query.where(CrewMember.crew_id == crew_id)
    result = await db.execute(query)
    return list(result.scalars().all())


async def get_crew_member_by_id(db: AsyncSession, member_id: UUID) -> CrewMember:
    member = await db.get(CrewMember, member_id)
    if not member:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Crew member with ID {member_id} not found",
        )
    return member


async def assign_member_to_crew(db: AsyncSession, member_id: UUID, crew_id: UUID) -> CrewMember:
    member = await get_crew_member_by_id(db, member_id)
    await get_crew_by_id(db, crew_id)
    member.crew_id = crew_id
    await db.commit()
    await db.refresh(member)
    return member


# Aggregated Telemetry Endpoint
async def get_mission_roster_telemetry(
    db: AsyncSession, mission_id: UUID
) -> List[AstronautTelemetrySummary]:
    mission = await get_mission_by_id(db, mission_id)
    summaries: List[AstronautTelemetrySummary] = []
    now = datetime.now(timezone.utc)

    for crew in mission.crews:
        for member in crew.members:
            # Query recent assessments for member
            assessments_res = await db.execute(
                select(HealthAssessment)
                .where(HealthAssessment.crew_member_id == member.id)
                .order_by(HealthAssessment.submitted_at.desc())
            )
            assessments = list(assessments_res.scalars().all())

            latest_eva = next((a for a in assessments if a.assessment_type == "EVA"), None)
            latest_daily = next((a for a in assessments if a.assessment_type == "DAILY"), None)
            latest_fatigue = next((a for a in assessments if a.assessment_type == "FATIGUE"), None)

            # Determine health_status
            if latest_daily:
                health_status = latest_daily.status
            else:
                health_status = "NOMINAL"

            # Determine eva_status
            if latest_eva:
                eva_status = latest_eva.status
            else:
                eva_status = "NOT_READY"

            # Determine fatigue score
            fatigue_score = latest_fatigue.score if latest_fatigue else 100.0

            # Latest vitals
            if latest_daily and latest_daily.metrics:
                hr = int(latest_daily.metrics.get("heart_rate", member.baselines.get("resting_heart_rate", 70)))
                sys_bp = int(latest_daily.metrics.get("systolic_bp", member.baselines.get("blood_pressure_systolic", 120)))
                dia_bp = int(latest_daily.metrics.get("diastolic_bp", member.baselines.get("blood_pressure_diastolic", 80)))
            elif latest_eva and latest_eva.metrics:
                hr = int(latest_eva.metrics.get("heart_rate", member.baselines.get("resting_heart_rate", 70)))
                sys_bp = int(latest_eva.metrics.get("systolic_bp", member.baselines.get("blood_pressure_systolic", 120)))
                dia_bp = int(latest_eva.metrics.get("diastolic_bp", member.baselines.get("blood_pressure_diastolic", 80)))
            else:
                hr = int(member.baselines.get("resting_heart_rate", 70))
                sys_bp = int(member.baselines.get("blood_pressure_systolic", 120))
                dia_bp = int(member.baselines.get("blood_pressure_diastolic", 80))

            # Completed within 24h
            daily_completed = False
            if latest_daily and latest_daily.submitted_at:
                sub_time = latest_daily.submitted_at
                if sub_time.tzinfo is None:
                    sub_time = sub_time.replace(tzinfo=timezone.utc)
                if (now - sub_time) <= timedelta(hours=24):
                    daily_completed = True

            role_str = (member.role or "").upper().replace(" ", "_")
            if role_str in CrewMemberRole._value2member_map_:
                role_val = CrewMemberRole(role_str)
            elif member.role in CrewMemberRole._value2member_map_:
                role_val = CrewMemberRole(member.role)
            else:
                role_val = CrewMemberRole.MISSION_SPECIALIST

            # Query latest actigraphy telemetry and sleep epoch
            latest_telem_res = await db.execute(
                select(ActigraphyTelemetry)
                .where(ActigraphyTelemetry.crew_member_id == member.id)
                .order_by(ActigraphyTelemetry.timestamp_met.desc())
                .limit(1)
            )
            latest_telem = latest_telem_res.scalars().first()
            sync_status_val = latest_telem.sync_status if latest_telem else "ONLINE"

            latest_epoch_res = await db.execute(
                select(SleepEpochSummary)
                .where(SleepEpochSummary.crew_member_id == member.id)
                .order_by(SleepEpochSummary.sleep_window_end_met.desc())
                .limit(1)
            )
            latest_epoch = latest_epoch_res.scalars().first()
            sleep_hours_val = latest_epoch.total_sleep_hours if latest_epoch else None

            summaries.append(
                AstronautTelemetrySummary(
                    crew_member_id=member.id,
                    name=member.name,
                    callsign=member.callsign,
                    role=role_val,
                    crew_name=crew.name,
                    health_status=health_status,
                    eva_status=eva_status,
                    fatigue_score=fatigue_score,
                    latest_hr=hr,
                    latest_systolic_bp=sys_bp,
                    latest_diastolic_bp=dia_bp,
                    daily_assessment_completed=daily_completed,
                    sync_status=sync_status_val,
                    latest_sleep_hours=sleep_hours_val,
                )
            )

    return summaries


async def get_crew_member_telemetry_preset(
    db: AsyncSession,
    crew_member_id: UUID,
    mode: str = "baseline",
) -> TelemetryPresetResponse:
    member = await get_crew_member_by_id(db, crew_member_id)

    baselines = member.baselines if isinstance(member.baselines, dict) else {}

    # Nominal spaceflight defaults: HR 65, Systolic 120, Diastolic 80, Temp 36.8, Glucose 95, Sleep 8.0, Mood 8
    hr = baselines.get("resting_heart_rate")
    hr_val = int(hr) if hr is not None else 65

    sys_bp = baselines.get("blood_pressure_systolic")
    sys_val = int(sys_bp) if sys_bp is not None else 120

    dia_bp = baselines.get("blood_pressure_diastolic")
    dia_val = int(dia_bp) if dia_bp is not None else 80

    temp = baselines.get("body_temperature")
    temp_val = float(temp) if temp is not None else 36.8

    glucose = baselines.get("blood_glucose")
    glucose_val = int(glucose) if glucose is not None else 95

    sleep = baselines.get("target_sleep_hours")
    sleep_val = float(sleep) if sleep is not None else 8.0

    mood = baselines.get("mood_score")
    mood_val = int(mood) if mood is not None else 8

    if mode == "latest_nominal":
        stmt = (
            select(HealthAssessment)
            .where(
                HealthAssessment.crew_member_id == crew_member_id,
                HealthAssessment.assessment_type == "DAILY",
                HealthAssessment.status.in_(["NOMINAL", "READY"]),
            )
            .order_by(HealthAssessment.submitted_at.desc())
            .limit(1)
        )
        res = await db.execute(stmt)
        latest_daily = res.scalar_one_or_none()
        if latest_daily and latest_daily.metrics:
            m = latest_daily.metrics
            preset = PresetVitals(
                heart_rate=int(m.get("heart_rate", hr_val)),
                systolic_bp=int(m.get("systolic_bp", sys_val)),
                diastolic_bp=int(m.get("diastolic_bp", dia_val)),
                body_temperature=float(m.get("body_temperature", temp_val)),
                blood_glucose=int(m.get("blood_glucose", glucose_val)),
                sleep_hours=float(m.get("sleep_hours", sleep_val)),
                mood_score=int(m.get("mood_score", mood_val)),
            )
            return TelemetryPresetResponse(
                crew_member_id=str(member.id),
                crew_member_name=member.name,
                preset_vitals=preset,
                source="LATEST_NOMINAL_TELEMETRY",
            )

    preset = PresetVitals(
        heart_rate=hr_val,
        systolic_bp=sys_val,
        diastolic_bp=dia_val,
        body_temperature=temp_val,
        blood_glucose=glucose_val,
        sleep_hours=sleep_val,
        mood_score=mood_val,
    )

    return TelemetryPresetResponse(
        crew_member_id=str(member.id),
        crew_member_name=member.name,
        preset_vitals=preset,
        source="ASTRONAUT_BASELINE_TELEMETRY",
    )


