from __future__ import annotations
from typing import List, Optional
from uuid import UUID
from fastapi import APIRouter, Depends, Query, status
from sqlalchemy.ext.asyncio import AsyncSession
from app.core.database import get_db
from app.schemas.alert import HealthAlertRead
from app.services.alert_service import acknowledge_alert, list_alerts

router = APIRouter(prefix="/api/alerts", tags=["Alerts"])


@router.get("", response_model=List[HealthAlertRead], status_code=status.HTTP_200_OK)
async def api_list_alerts(
    crew_member_id: Optional[UUID] = Query(None),
    mission_id: Optional[UUID] = Query(None),
    severity: Optional[str] = Query(None),
    acknowledged: Optional[bool] = Query(None),
    db: AsyncSession = Depends(get_db),
) -> List[HealthAlertRead]:
    alerts = await list_alerts(
        db,
        crew_member_id=crew_member_id,
        mission_id=mission_id,
        severity=severity,
        acknowledged=acknowledged,
    )
    return [HealthAlertRead.model_validate(a) for a in alerts]


@router.patch("/{alert_id}/acknowledge", response_model=HealthAlertRead, status_code=status.HTTP_200_OK)
async def api_acknowledge_alert(
    alert_id: UUID,
    db: AsyncSession = Depends(get_db),
) -> HealthAlertRead:
    alert = await acknowledge_alert(db, alert_id)
    return HealthAlertRead.model_validate(alert)

