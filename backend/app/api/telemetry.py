from __future__ import annotations
from typing import List, Optional
from uuid import UUID
from fastapi import APIRouter, Depends, Query, status
from sqlalchemy.ext.asyncio import AsyncSession
from app.core.database import get_db
from app.schemas.telemetry import (
    ActigraphyBatchIngestRequest,
    ActigraphyTelemetryResponse,
    IngestResultResponse,
    SimulateTelemetryRequest,
    SimulationResultResponse,
    SleepEpochSummaryResponse,
)
from app.services.roster_service import get_crew_member_by_id
from app.services.telemetry_service import TelemetryService

router = APIRouter(prefix="/api/telemetry", tags=["Telemetry & Actigraphy"])


@router.post(
    "/actigraphy",
    response_model=IngestResultResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Ingest batch of wearable actigraphy telemetry packets",
)
async def api_ingest_actigraphy(
    payload: ActigraphyBatchIngestRequest,
    db: AsyncSession = Depends(get_db),
) -> IngestResultResponse:
    return await TelemetryService.ingest_actigraphy_batch(db, payload)


@router.get(
    "/actigraphy/{crew_member_id}",
    response_model=List[ActigraphyTelemetryResponse],
    status_code=status.HTTP_200_OK,
    summary="Query time-series actigraphy telemetry for an astronaut",
)
async def api_get_actigraphy_history(
    crew_member_id: UUID,
    start_met: Optional[float] = Query(None, ge=0.0, description="Start MET in hours"),
    end_met: Optional[float] = Query(None, ge=0.0, description="End MET in hours"),
    limit: int = Query(100, ge=1, le=1000, description="Max packets to retrieve"),
    db: AsyncSession = Depends(get_db),
) -> List[ActigraphyTelemetryResponse]:
    # Validate crew member existence
    await get_crew_member_by_id(db, crew_member_id)
    records = await TelemetryService.get_actigraphy_history(
        db, crew_member_id, start_met=start_met, end_met=end_met, limit=limit
    )
    return [ActigraphyTelemetryResponse.model_validate(r) for r in records]


@router.get(
    "/sleep-summary/{crew_member_id}",
    response_model=List[SleepEpochSummaryResponse],
    status_code=status.HTTP_200_OK,
    summary="Retrieve latest aggregated sleep epoch summaries for an astronaut",
)
async def api_get_sleep_summaries(
    crew_member_id: UUID,
    limit: int = Query(5, ge=1, le=100, description="Number of epoch summaries to retrieve"),
    db: AsyncSession = Depends(get_db),
) -> List[SleepEpochSummaryResponse]:
    # Validate crew member existence
    await get_crew_member_by_id(db, crew_member_id)
    epochs = await TelemetryService.get_sleep_epoch_summaries(db, crew_member_id, limit=limit)
    return [SleepEpochSummaryResponse.model_validate(e) for e in epochs]


@router.post(
    "/simulate-stream",
    response_model=SimulationResultResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Simulate synthetic NASA ARCHeR actigraphy telemetry curve",
)
async def api_simulate_stream(
    payload: SimulateTelemetryRequest,
    db: AsyncSession = Depends(get_db),
) -> SimulationResultResponse:
    return await TelemetryService.simulate_stream(db, payload)
