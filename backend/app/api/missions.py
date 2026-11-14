from __future__ import annotations
from typing import List
from uuid import UUID
from fastapi import APIRouter, Depends, status
from sqlalchemy.ext.asyncio import AsyncSession
from app.core.database import get_db
from app.schemas.roster import (
    AstronautTelemetrySummary,
    MissionCreate,
    MissionPatch,
    MissionRead,
)
from app.services.roster_service import (
    create_mission,
    get_mission_by_id,
    get_mission_roster_telemetry,
    list_missions,
    patch_mission,
)

router = APIRouter(prefix="/api/missions", tags=["Missions"])


@router.post("", response_model=MissionRead, status_code=status.HTTP_201_CREATED)
async def api_create_mission(
    payload: MissionCreate,
    db: AsyncSession = Depends(get_db),
) -> MissionRead:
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

