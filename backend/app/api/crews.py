from __future__ import annotations
from typing import List, Optional
from uuid import UUID
from fastapi import APIRouter, Depends, Query, status
from sqlalchemy.ext.asyncio import AsyncSession
from app.core.database import get_db
from app.schemas.roster import CrewCreate, CrewRead
from app.services.roster_service import (
    assign_crew_to_mission,
    create_crew,
    get_crew_by_id,
    list_crews,
)

router = APIRouter(prefix="/api/crews", tags=["Crews"])


@router.post("", response_model=CrewRead, status_code=status.HTTP_201_CREATED)
async def api_create_crew(
    payload: CrewCreate,
    db: AsyncSession = Depends(get_db),
) -> CrewRead:
    return await create_crew(db, payload)


@router.get("", response_model=List[CrewRead], status_code=status.HTTP_200_OK)
async def api_list_crews(
    mission_id: Optional[UUID] = Query(None, description="Filter crews by mission ID"),
    db: AsyncSession = Depends(get_db),
) -> List[CrewRead]:
    return await list_crews(db, mission_id)


@router.get("/{crew_id}", response_model=CrewRead, status_code=status.HTTP_200_OK)
async def api_get_crew(
    crew_id: UUID,
    db: AsyncSession = Depends(get_db),
) -> CrewRead:
    return await get_crew_by_id(db, crew_id)


@router.put("/{crew_id}/mission/{mission_id}", response_model=CrewRead, status_code=status.HTTP_200_OK)
async def api_assign_crew_to_mission(
    crew_id: UUID,
    mission_id: UUID,
    db: AsyncSession = Depends(get_db),
) -> CrewRead:
    return await assign_crew_to_mission(db, crew_id, mission_id)

