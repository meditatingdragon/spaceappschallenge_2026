from __future__ import annotations
from typing import List, Optional
from uuid import UUID
from fastapi import APIRouter, Depends, Query, status
from sqlalchemy.ext.asyncio import AsyncSession
from app.core.database import get_db
from app.schemas.roster import CrewMemberCreate, CrewMemberRead, TelemetryPresetResponse
from app.services.roster_service import (
    assign_member_to_crew,
    create_crew_member,
    get_crew_member_by_id,
    get_crew_member_telemetry_preset,
    list_crew_members,
)

router = APIRouter(prefix="/api/crew-members", tags=["Crew Members"])


@router.post("", response_model=CrewMemberRead, status_code=status.HTTP_201_CREATED)
async def api_create_crew_member(
    payload: CrewMemberCreate,
    db: AsyncSession = Depends(get_db),
) -> CrewMemberRead:
    return await create_crew_member(db, payload)


@router.get("", response_model=List[CrewMemberRead], status_code=status.HTTP_200_OK)
async def api_list_crew_members(
    crew_id: Optional[UUID] = Query(None, description="Filter members by crew ID"),
    db: AsyncSession = Depends(get_db),
) -> List[CrewMemberRead]:
    return await list_crew_members(db, crew_id)


@router.get("/{member_id}", response_model=CrewMemberRead, status_code=status.HTTP_200_OK)
async def api_get_crew_member(
    member_id: UUID,
    db: AsyncSession = Depends(get_db),
) -> CrewMemberRead:
    return await get_crew_member_by_id(db, member_id)


@router.get(
    "/{crew_member_id}/telemetry-preset",
    response_model=TelemetryPresetResponse,
    status_code=status.HTTP_200_OK,
    summary="Get astronaut baseline telemetry preset for daily assessments",
)
async def api_get_crew_member_telemetry_preset(
    crew_member_id: UUID,
    mode: str = Query("baseline", description="Preset mode: baseline or latest_nominal"),
    db: AsyncSession = Depends(get_db),
) -> TelemetryPresetResponse:
    return await get_crew_member_telemetry_preset(db, crew_member_id, mode=mode)



@router.put("/{member_id}/crew/{crew_id}", response_model=CrewMemberRead, status_code=status.HTTP_200_OK)
async def api_assign_member_to_crew(
    member_id: UUID,
    crew_id: UUID,
    db: AsyncSession = Depends(get_db),
) -> CrewMemberRead:
    return await assign_member_to_crew(db, member_id, crew_id)

