from __future__ import annotations
from typing import List, Optional
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession
from app.core.database import get_db
from app.scenarios.catalog import get_scenario_by_id, list_all_scenarios
from app.scenarios.schemas import ScenarioManifest
from app.schemas.scenarios import (
    ScenarioApplyOptions,
    ScenarioApplyResponse,
    ScenarioResetResponse,
    ScenarioSummaryResponse,
)
from app.services.scenario_seed_service import ScenarioSeedService

router = APIRouter(prefix="/api/scenarios", tags=["Scenarios"])


@router.get("", response_model=List[ScenarioSummaryResponse], status_code=status.HTTP_200_OK)
async def api_list_scenarios() -> List[ScenarioSummaryResponse]:
    """List summary cards for all available simulation scenario blueprints."""
    manifests = list_all_scenarios()
    return [
        ScenarioSummaryResponse(
            scenario_id=m.metadata.scenario_id,
            scenario_name=m.metadata.scenario_name,
            description=m.metadata.description,
            mission_phase=m.metadata.mission_phase,
            target_hazard=m.metadata.target_hazard,
            clinical_category=m.metadata.clinical_category,
            severity=m.metadata.severity,
            primary_astronaut=m.metadata.primary_astronaut,
            expected_score=m.metadata.expected_score,
            expected_status=m.metadata.expected_status,
        )
        for m in manifests
    ]


@router.get("/{scenario_id}", response_model=ScenarioManifest, status_code=status.HTTP_200_OK)
async def api_get_scenario(scenario_id: str) -> ScenarioManifest:
    """Retrieve full blueprint manifest for a specific simulation scenario."""
    manifest = get_scenario_by_id(scenario_id)
    if not manifest:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Scenario with ID '{scenario_id}' was not found in the catalog.",
        )
    return manifest


@router.post("/{scenario_id}/apply", response_model=ScenarioApplyResponse, status_code=status.HTTP_201_CREATED)
async def api_apply_scenario(
    scenario_id: str,
    payload: Optional[ScenarioApplyOptions] = None,
    db: AsyncSession = Depends(get_db),
) -> ScenarioApplyResponse:
    """Atomically seeds and activates a simulation scenario into the live database."""
    manifest = get_scenario_by_id(scenario_id)
    if not manifest:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Scenario with ID '{scenario_id}' not found.",
        )

    options = payload or ScenarioApplyOptions()
    try:
        result = await ScenarioSeedService.seed_scenario(
            db,
            scenario_id,
            reset_existing=options.reset_existing,
            activate_mission=options.activate_mission,
        )
        return ScenarioApplyResponse(**result)
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to apply scenario '{scenario_id}': {e}",
        )


@router.post("/reset", response_model=ScenarioResetResponse, status_code=status.HTTP_200_OK)
async def api_reset_scenarios(db: AsyncSession = Depends(get_db)) -> ScenarioResetResponse:
    """Cleans all active simulation scenario records and resets database to nominal state."""
    try:
        count = await ScenarioSeedService.reset_all_simulation_data(db)
        return ScenarioResetResponse(
            success=True,
            cleared_scenarios_count=count,
            message=f"Successfully reset {count} simulation mission record(s).",
        )
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to reset simulation data: {e}",
        )
