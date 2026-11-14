from __future__ import annotations
from typing import List, Optional, Union
from uuid import UUID
from fastapi import APIRouter, Depends, Query, status
from sqlalchemy.ext.asyncio import AsyncSession
from app.core.database import get_db
from app.schemas.roster import (
    AstronautTelemetrySummary,
    MissionCreate,
    MissionPatch,
    MissionRead,
)
from app.schemas.mission_profile import (
    METEvaluationRequest,
    MissionCreateWithProfileRequest,
    MissionProfileResponse,
    MissionProfileUpdateSchema,
    MissionTaskResponse,
    ScheduleEventCreate,
    ScheduleEventResponse,
    ScreeningEvaluationResult,
    TaskBulkUpdateRequest,
)
from app.services.mission_service import (
    create_mission_with_profile,
    create_schedule_event,
    get_mission_profile_response,
    get_mission_tasks,
    get_schedule_events,
    update_mission_profile,
    update_mission_tasks,
)
from app.services.roster_service import (
    create_mission,
    get_mission_by_id,
    get_mission_roster_telemetry,
    list_missions,
    patch_mission,
)
from app.services.schedule_screening_service import ScheduleScreeningService

router = APIRouter(prefix="/api/missions", tags=["Missions"])


@router.post("", response_model=MissionRead, status_code=status.HTTP_201_CREATED)
async def api_create_mission(
    payload: Union[MissionCreateWithProfileRequest, MissionCreate],
    db: AsyncSession = Depends(get_db),
) -> MissionRead:
    if isinstance(payload, MissionCreateWithProfileRequest):
        mission = await create_mission_with_profile(db, payload)
        return MissionRead.model_validate(mission)
    return await create_mission(db, payload)


@router.get("", response_model=List[MissionRead], status_code=status.HTTP_200_OK)
async def api_list_missions(
    db: AsyncSession = Depends(get_db),
) -> List[MissionRead]:
    return await list_missions(db)


@router.get("/{mission_id}", response_model=MissionRead, status_code=status.HTTP_200_OK)
async def api_get_mission(
    mission_id: UUID,
    db: AsyncSession = Depends(get_db),
) -> MissionRead:
    return await get_mission_by_id(db, mission_id)


@router.patch("/{mission_id}", response_model=MissionRead, status_code=status.HTTP_200_OK)
async def api_patch_mission(
    mission_id: UUID,
    payload: MissionPatch,
    db: AsyncSession = Depends(get_db),
) -> MissionRead:
    return await patch_mission(db, mission_id, payload)


@router.get(
    "/{mission_id}/roster-telemetry",
    response_model=List[AstronautTelemetrySummary],
    status_code=status.HTTP_200_OK,
)
async def api_get_mission_roster_telemetry(
    mission_id: UUID,
    db: AsyncSession = Depends(get_db),
) -> List[AstronautTelemetrySummary]:
    return await get_mission_roster_telemetry(db, mission_id)


# Mission Profile Endpoints
@router.get(
    "/{mission_id}/profile",
    response_model=MissionProfileResponse,
    status_code=status.HTTP_200_OK,
)
async def api_get_mission_profile(
    mission_id: UUID,
    db: AsyncSession = Depends(get_db),
) -> MissionProfileResponse:
    return await get_mission_profile_response(db, mission_id)


@router.put(
    "/{mission_id}/profile",
    response_model=MissionProfileResponse,
    status_code=status.HTTP_200_OK,
)
async def api_update_mission_profile(
    mission_id: UUID,
    payload: MissionProfileUpdateSchema,
    db: AsyncSession = Depends(get_db),
) -> MissionProfileResponse:
    return await update_mission_profile(db, mission_id, payload)


# Tasks Endpoints
@router.get(
    "/{mission_id}/tasks",
    response_model=List[MissionTaskResponse],
    status_code=status.HTTP_200_OK,
)
async def api_get_mission_tasks(
    mission_id: UUID,
    db: AsyncSession = Depends(get_db),
) -> List[MissionTaskResponse]:
    return await get_mission_tasks(db, mission_id)


@router.put(
    "/{mission_id}/tasks",
    response_model=List[MissionTaskResponse],
    status_code=status.HTTP_200_OK,
)
async def api_update_mission_tasks(
    mission_id: UUID,
    payload: TaskBulkUpdateRequest,
    db: AsyncSession = Depends(get_db),
) -> List[MissionTaskResponse]:
    return await update_mission_tasks(db, mission_id, payload)


# Schedule Events Endpoints
@router.get(
    "/{mission_id}/schedule-events",
    response_model=List[ScheduleEventResponse],
    status_code=status.HTTP_200_OK,
)
async def api_get_schedule_events(
    mission_id: UUID,
    event_type: Optional[str] = Query(None),
    screening_required: Optional[bool] = Query(None),
    db: AsyncSession = Depends(get_db),
) -> List[ScheduleEventResponse]:
    return await get_schedule_events(db, mission_id, event_type, screening_required)


@router.post(
    "/{mission_id}/schedule-events",
    response_model=ScheduleEventResponse,
    status_code=status.HTTP_201_CREATED,
)
async def api_create_schedule_event(
    mission_id: UUID,
    payload: ScheduleEventCreate,
    db: AsyncSession = Depends(get_db),
) -> ScheduleEventResponse:
    return await create_schedule_event(db, mission_id, payload)


@router.post(
    "/{mission_id}/schedule-events/evaluate-screenings",
    response_model=ScreeningEvaluationResult,
    status_code=status.HTTP_200_OK,
)
async def api_evaluate_mission_screenings(
    mission_id: UUID,
    payload: METEvaluationRequest,
    db: AsyncSession = Depends(get_db),
) -> ScreeningEvaluationResult:
    return await ScheduleScreeningService.evaluate_mission_screenings(
        db, mission_id, payload.current_met_hours
    )
