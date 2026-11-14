from __future__ import annotations
from datetime import datetime, timezone
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import text
from sqlalchemy.ext.asyncio import AsyncSession
from app.core.database import get_db
from app.schemas.common import HealthCheckResponse, ReadinessCheckResponse

router = APIRouter(tags=["Health"])


@router.get("/healthz", response_model=HealthCheckResponse, status_code=status.HTTP_200_OK)
async def healthz() -> HealthCheckResponse:
    return HealthCheckResponse(
        status="ok",
        service="crew-health-backend",
        timestamp=datetime.now(timezone.utc),
    )


@router.get("/readyz", response_model=ReadinessCheckResponse, status_code=status.HTTP_200_OK)
async def readyz(db: AsyncSession = Depends(get_db)) -> ReadinessCheckResponse:
    try:
        await db.execute(text("SELECT 1"))
        return ReadinessCheckResponse(
            status="ready",
            database="connected",
            migration_revision="head",
        )
    except Exception as exc:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail=f"Database connectivity failure: {str(exc)}",
        )

