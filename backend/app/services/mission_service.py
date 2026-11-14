from __future__ import annotations
from datetime import datetime, timezone
import math
from typing import List, Optional
from uuid import UUID
from fastapi import HTTPException, status
from sqlalchemy import delete, select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from app.models.mission_profile import (
    MissionProfile,
    MissionTask,
    ScheduleEvent,
    SpaceEnvironment,
)
from app.models.roster import Mission
from app.schemas.mission_profile import (
    MissionCreateWithProfileRequest,
    MissionProfileResponse,
    MissionProfileUpdateSchema,
    MissionTaskCreate,
    MissionTaskResponse,
    ScheduleEventCreate,
    ScheduleEventResponse,
    SpaceEnvironmentResponse,
    TaskBulkUpdateRequest,
)


def _build_profile_response(mission: Mission, profile: MissionProfile) -> MissionProfileResponse:
    duration_hours = mission.duration_hours if mission.duration_hours is not None else mission.duration_days * 24
    duration_days = mission.duration_days

    space_env_response = None
    if profile.space_environment:
        space_env_response = SpaceEnvironmentResponse.model_validate(profile.space_environment)

    tasks_response = [MissionTaskResponse.model_validate(t) for t in (profile.tasks or [])]
    schedule_events_response = [
        ScheduleEventResponse.model_validate(e) for e in (profile.schedule_events or [])
    ]

    return MissionProfileResponse(
        id=profile.id,
        mission_id=mission.id,
        eclss_description=profile.eclss_description,
        mission_locations=profile.mission_locations,
        cabin_nominal_pressure_kpa=profile.cabin_nominal_pressure_kpa,
        o2_percentage=profile.o2_percentage,
        co2_partial_pressure_mmhg=profile.co2_partial_pressure_mmhg,
        cabin_temperature_celsius=profile.cabin_temperature_celsius,
        relative_humidity_percentage=profile.relative_humidity_percentage,
        duration_hours=duration_hours,
        duration_days=duration_days,
        space_environment=space_env_response,
        tasks=tasks_response,
        schedule_events=schedule_events_response,
        tasks_count=len(tasks_response),
        schedule_events_count=len(schedule_events_response),
        created_at=profile.created_at,
        updated_at=profile.updated_at,
    )


async def create_mission_with_profile(
    db: AsyncSession, payload: MissionCreateWithProfileRequest
) -> Mission:
    duration_days = math.ceil(payload.duration_hours / 24)
    mission = Mission(
        name=payload.name,
        phase=payload.phase,
        duration_days=duration_days,
        duration_hours=payload.duration_hours,
        comm_delay_sec=payload.comm_delay_sec,
        status="PLANNED",
    )
    db.add(mission)
    await db.flush()

    # Always create MissionProfile when creating via MissionCreateWithProfileRequest
    if payload.eclss:
        profile = MissionProfile(
            mission_id=mission.id,
            eclss_description=payload.eclss.eclss_description,
            mission_locations=payload.eclss.mission_locations,
            cabin_nominal_pressure_kpa=payload.eclss.cabin_nominal_pressure_kpa,
            o2_percentage=payload.eclss.o2_percentage,
            co2_partial_pressure_mmhg=payload.eclss.co2_partial_pressure_mmhg,
            cabin_temperature_celsius=payload.eclss.cabin_temperature_celsius,
            relative_humidity_percentage=payload.eclss.relative_humidity_percentage,
        )
    else:
        profile = MissionProfile(
            mission_id=mission.id,
            eclss_description="Nominal ECLSS Configuration",
            mission_locations=[payload.phase],
            cabin_nominal_pressure_kpa=101.3,
            o2_percentage=21.0,
            co2_partial_pressure_mmhg=2.5,
            cabin_temperature_celsius=21.0,
            relative_humidity_percentage=45.0,
        )
    db.add(profile)
    await db.flush()

    if payload.space_environment:
        env = SpaceEnvironment(
            profile_id=profile.id,
            surface_location_lat=payload.space_environment.surface_location_lat,
            surface_location_lon=payload.space_environment.surface_location_lon,
            surface_location_name=payload.space_environment.surface_location_name,
            surface_temperature_kelvin=payload.space_environment.surface_temperature_kelvin,
            temperature_gradient_k_per_hr=payload.space_environment.temperature_gradient_k_per_hr,
            micrometeoroid_flux=payload.space_environment.micrometeoroid_flux,
            dust_particulate_index=payload.space_environment.dust_particulate_index,
            cosmic_radiation_gcr_msv_day=payload.space_environment.cosmic_radiation_gcr_msv_day,
            gravity_profile_g=payload.space_environment.gravity_profile_g,
        )
        db.add(env)

    for t in payload.tasks:
        task = MissionTask(
            profile_id=profile.id,
            task_id=t.task_id,
            title=t.title,
            description=t.description,
            priority=t.priority,
            estimated_duration_hours=t.estimated_duration_hours,
            assigned_roles=t.assigned_roles,
            phase=t.phase,
            order_index=t.order_index,
        )
        db.add(task)

    for e in payload.schedule_events:
        event = ScheduleEvent(
            profile_id=profile.id,
            event_id=e.event_id,
            title=e.title,
            description=e.description,
            event_type=e.event_type,
            severity_risk_level=e.severity_risk_level,
            scheduled_met_hours=e.scheduled_met_hours,
            estimated_duration_hours=e.estimated_duration_hours,
            requires_pre_objective_screening=e.requires_pre_objective_screening,
            pre_screening_lead_time_hours=e.pre_screening_lead_time_hours,
        )
        db.add(event)

    await db.commit()

    # Re-fetch with loaded profile
    result = await db.execute(
        select(Mission)
        .where(Mission.id == mission.id)
        .options(
            selectinload(Mission.profile).selectinload(MissionProfile.space_environment),
            selectinload(Mission.profile).selectinload(MissionProfile.tasks),
            selectinload(Mission.profile).selectinload(MissionProfile.schedule_events),
        )
    )
    return result.scalar_one()


async def get_mission_profile_response(
    db: AsyncSession, mission_id: UUID
) -> MissionProfileResponse:
    mission = await db.get(Mission, mission_id)
    if not mission:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Mission with ID {mission_id} not found",
        )

    profile_res = await db.execute(
        select(MissionProfile)
        .where(MissionProfile.mission_id == mission_id)
        .options(
            selectinload(MissionProfile.space_environment),
            selectinload(MissionProfile.tasks),
            selectinload(MissionProfile.schedule_events),
        )
    )
    profile = profile_res.scalar_one_or_none()
    if not profile:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Profile for mission {mission_id} not found",
        )

    return _build_profile_response(mission, profile)


async def update_mission_profile(
    db: AsyncSession, mission_id: UUID, payload: MissionProfileUpdateSchema
) -> MissionProfileResponse:
    mission = await db.get(Mission, mission_id)
    if not mission:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Mission with ID {mission_id} not found",
        )

    profile_res = await db.execute(
        select(MissionProfile)
        .where(MissionProfile.mission_id == mission_id)
        .options(
            selectinload(MissionProfile.space_environment),
            selectinload(MissionProfile.tasks),
            selectinload(MissionProfile.schedule_events),
        )
    )
    profile = profile_res.scalar_one_or_none()
    if not profile:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Profile for mission {mission_id} not found",
        )

    if payload.duration_hours is not None:
        mission.duration_hours = payload.duration_hours
        mission.duration_days = math.ceil(payload.duration_hours / 24)

    if payload.eclss is not None:
        profile.eclss_description = payload.eclss.eclss_description
        profile.mission_locations = payload.eclss.mission_locations
        profile.cabin_nominal_pressure_kpa = payload.eclss.cabin_nominal_pressure_kpa
        profile.o2_percentage = payload.eclss.o2_percentage
        profile.co2_partial_pressure_mmhg = payload.eclss.co2_partial_pressure_mmhg
        profile.cabin_temperature_celsius = payload.eclss.cabin_temperature_celsius
        profile.relative_humidity_percentage = payload.eclss.relative_humidity_percentage

    if payload.space_environment is not None:
        if profile.space_environment:
            for k, v in payload.space_environment.model_dump().items():
                setattr(profile.space_environment, k, v)
        else:
            env = SpaceEnvironment(
                profile_id=profile.id,
                **payload.space_environment.model_dump(),
            )
            db.add(env)

    await db.commit()
    return await get_mission_profile_response(db, mission_id)


async def get_mission_tasks(
    db: AsyncSession, mission_id: UUID
) -> List[MissionTaskResponse]:
    mission = await db.get(Mission, mission_id)
    if not mission:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Mission with ID {mission_id} not found",
        )

    profile_res = await db.execute(
        select(MissionProfile)
        .where(MissionProfile.mission_id == mission_id)
        .options(selectinload(MissionProfile.tasks))
    )
    profile = profile_res.scalar_one_or_none()
    if not profile:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Profile for mission {mission_id} not found",
        )

    tasks_res = await db.execute(
        select(MissionTask)
        .where(MissionTask.profile_id == profile.id)
        .order_by(MissionTask.order_index.asc())
    )
    tasks = list(tasks_res.scalars().all())
    return [MissionTaskResponse.model_validate(t) for t in tasks]


async def update_mission_tasks(
    db: AsyncSession, mission_id: UUID, payload: TaskBulkUpdateRequest
) -> List[MissionTaskResponse]:
    mission = await db.get(Mission, mission_id)
    if not mission:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Mission with ID {mission_id} not found",
        )

    profile_res = await db.execute(
        select(MissionProfile).where(MissionProfile.mission_id == mission_id)
    )
    profile = profile_res.scalar_one_or_none()
    if not profile:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Profile for mission {mission_id} not found",
        )

    # Delete existing tasks
    await db.execute(delete(MissionTask).where(MissionTask.profile_id == profile.id))

    # Add new tasks
    new_tasks = []
    for t in payload.tasks:
        task = MissionTask(
            profile_id=profile.id,
            task_id=t.task_id,
            title=t.title,
            description=t.description,
            priority=t.priority,
            estimated_duration_hours=t.estimated_duration_hours,
            assigned_roles=t.assigned_roles,
            phase=t.phase,
            order_index=t.order_index,
        )
        db.add(task)
        new_tasks.append(task)

    await db.commit()

    tasks_res = await db.execute(
        select(MissionTask)
        .where(MissionTask.profile_id == profile.id)
        .order_by(MissionTask.order_index.asc())
    )
    saved_tasks = list(tasks_res.scalars().all())
    return [MissionTaskResponse.model_validate(t) for t in saved_tasks]


async def get_schedule_events(
    db: AsyncSession,
    mission_id: UUID,
    event_type: Optional[str] = None,
    screening_required: Optional[bool] = None,
) -> List[ScheduleEventResponse]:
    mission = await db.get(Mission, mission_id)
    if not mission:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Mission with ID {mission_id} not found",
        )

    profile_res = await db.execute(
        select(MissionProfile).where(MissionProfile.mission_id == mission_id)
    )
    profile = profile_res.scalar_one_or_none()
    if not profile:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Profile for mission {mission_id} not found",
        )

    query = select(ScheduleEvent).where(ScheduleEvent.profile_id == profile.id)
    if event_type:
        query = query.where(ScheduleEvent.event_type == event_type)
    if screening_required is not None:
        query = query.where(ScheduleEvent.requires_pre_objective_screening == screening_required)

    query = query.order_by(ScheduleEvent.scheduled_met_hours.asc())
    events_res = await db.execute(query)
    events = list(events_res.scalars().all())
    return [ScheduleEventResponse.model_validate(e) for e in events]


async def create_schedule_event(
    db: AsyncSession, mission_id: UUID, payload: ScheduleEventCreate
) -> ScheduleEventResponse:
    mission = await db.get(Mission, mission_id)
    if not mission:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Mission with ID {mission_id} not found",
        )

    profile_res = await db.execute(
        select(MissionProfile).where(MissionProfile.mission_id == mission_id)
    )
    profile = profile_res.scalar_one_or_none()
    if not profile:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Profile for mission {mission_id} not found",
        )

    event = ScheduleEvent(
        profile_id=profile.id,
        event_id=payload.event_id,
        title=payload.title,
        description=payload.description,
        event_type=payload.event_type,
        severity_risk_level=payload.severity_risk_level,
        scheduled_met_hours=payload.scheduled_met_hours,
        estimated_duration_hours=payload.estimated_duration_hours,
        requires_pre_objective_screening=payload.requires_pre_objective_screening,
        pre_screening_lead_time_hours=payload.pre_screening_lead_time_hours,
    )
    db.add(event)
    await db.commit()
    await db.refresh(event)
    return ScheduleEventResponse.model_validate(event)
