from __future__ import annotations
import pytest
from httpx import AsyncClient
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from app.models.alert import HealthAlert, Notification
from app.models.assessment import HealthAssessment
from app.models.assistant import AssistantTurn
from app.models.mission_profile import (
    MissionProfile,
    MissionTask,
    ScheduleEvent,
    SpaceEnvironment,
)
from app.models.roster import Crew, CrewMember, Mission
from app.scenarios.catalog import (
    get_scenario_by_id,
    get_scenario_catalog,
    list_all_scenarios,
)
from app.scenarios.schemas import ScenarioManifest
from app.services.scenario_seed_service import ScenarioSeedService


# ==========================================
# 1. BE-009: Schema & Fixture Catalog Tests
# ==========================================

def test_catalog_loads_all_scenarios():
    manifests = list_all_scenarios()
    assert len(manifests) == 4
    scenario_ids = {m.metadata.scenario_id for m in manifests}
    expected_ids = {
        "SIM-EVA-FATIGUE-001",
        "SIM-EVA-INJURY-002",
        "SIM-ECLSS-HYPERCAPNIA-003",
        "SIM-BEHAVIORAL-STRESS-004",
    }
    assert scenario_ids == expected_ids


def test_get_scenario_by_id_found():
    manifest = get_scenario_by_id("SIM-EVA-FATIGUE-001")
    assert manifest is not None
    assert isinstance(manifest, ScenarioManifest)
    assert manifest.metadata.scenario_id == "SIM-EVA-FATIGUE-001"
    assert manifest.metadata.primary_astronaut == "Commander Maya 'Nova' Lin"
    assert manifest.metadata.expected_score == 35.5
    assert manifest.metadata.expected_status == "NOT_READY"
    assert manifest.metadata.severity == "CRITICAL"
    assert manifest.metadata.target_hazard == "ISOLATION_CONFINEMENT"
    assert manifest.metadata.clinical_category == "COGNITIVE_PERFORMANCE"
    assert len(manifest.assessments) == 1
    assert manifest.assessments[0].metrics["pvt_reaction_time_ms"] == 465
    assert len(manifest.alerts) == 1
    assert manifest.alerts[0].severity == "CRITICAL"
    assert len(manifest.assistant_turns) == 1
    assert "/assessments/eva" in str(manifest.assistant_turns[0].tool_actions)


def test_get_scenario_by_id_injury():
    manifest = get_scenario_by_id("SIM-EVA-INJURY-002")
    assert manifest is not None
    assert manifest.metadata.scenario_id == "SIM-EVA-INJURY-002"
    assert manifest.metadata.primary_astronaut == "Dr. Aris Thorne"
    assert manifest.metadata.expected_score == 75.0
    assert manifest.metadata.expected_status == "CAUTION"
    assert manifest.metadata.severity == "ELEVATED"
    assert manifest.metadata.target_hazard == "ALTERED_GRAVITY"
    assert manifest.assessments[0].metrics["joint_musculoskeletal_pain"] is True
    assert "/assessments/ultrasound-guide" in str(manifest.assistant_turns[0].tool_actions)


def test_get_scenario_by_id_hypercapnia_multi_crew():
    manifest = get_scenario_by_id("SIM-ECLSS-HYPERCAPNIA-003")
    assert manifest is not None
    assert manifest.metadata.scenario_id == "SIM-ECLSS-HYPERCAPNIA-003"
    assert manifest.mission_profile is not None
    assert manifest.mission_profile.co2_partial_pressure_mmhg == 4.6
    # Multi-crew verification: 2 distinct crew members and assessments
    assert len(manifest.crew_members) == 2
    assert {m.name for m in manifest.crew_members} == {"Elena Vance", "Alex Mercer"}
    assert len(manifest.assessments) == 2
    assert manifest.metadata.severity == "CRITICAL"
    assert manifest.metadata.target_hazard == "HOSTILE_CLOSED_ENVIRONMENT"


def test_get_scenario_by_id_behavioral_stress():
    manifest = get_scenario_by_id("SIM-BEHAVIORAL-STRESS-004")
    assert manifest is not None
    assert manifest.metadata.scenario_id == "SIM-BEHAVIORAL-STRESS-004"
    assert manifest.metadata.primary_astronaut == "Elena Vance"
    assert manifest.metadata.expected_score == 68.0
    assert manifest.metadata.expected_status == "CAUTION"
    assert manifest.metadata.severity == "ADVISORY"
    assert manifest.metadata.target_hazard == "ISOLATION_CONFINEMENT"
    assert manifest.assessments[0].metrics["subjective_stress_rating"] == 8


def test_get_scenario_by_id_not_found():
    manifest = get_scenario_by_id("NON_EXISTENT_ID")
    assert manifest is None


# ==========================================
# 2. BE-010: Seeding Service Unit Tests
# ==========================================

@pytest.mark.asyncio
async def test_seed_single_scenario(db_session: AsyncSession):
    result = await ScenarioSeedService.seed_scenario(db_session, "SIM-EVA-FATIGUE-001")
    assert result["success"] is True
    assert result["scenario_id"] == "SIM-EVA-FATIGUE-001"
    assert result["mission_id"] is not None
    assert result["crew_id"] is not None
    assert len(result["crew_member_ids"]) == 1
    assert len(result["assessment_ids"]) == 1
    assert len(result["alert_ids"]) == 1
    assert len(result["notification_ids"]) == 1
    assert result["assistant_turn_id"] is not None

    # Verify database entities directly
    mission = await db_session.get(Mission, result["mission_id"])
    assert mission is not None
    assert mission.name == "Artemis III Polar Exploration"
    assert mission.status == "ACTIVE"

    profile = (
        await db_session.execute(
            select(MissionProfile).where(MissionProfile.mission_id == mission.id)
        )
    ).scalars().first()
    assert profile is not None
    assert profile.cabin_nominal_pressure_kpa == 101.3

    space_env = (
        await db_session.execute(
            select(SpaceEnvironment).where(SpaceEnvironment.profile_id == profile.id)
        )
    ).scalars().first()
    assert space_env is not None
    assert space_env.surface_location_lat == -89.9

    tasks = (
        await db_session.execute(
            select(MissionTask).where(MissionTask.profile_id == profile.id)
        )
    ).scalars().all()
    assert len(tasks) == 1

    events = (
        await db_session.execute(
            select(ScheduleEvent).where(ScheduleEvent.profile_id == profile.id)
        )
    ).scalars().all()
    assert len(events) == 1

    crew_member = await db_session.get(CrewMember, result["crew_member_ids"][0])
    assert crew_member is not None
    assert crew_member.name == "Commander Maya 'Nova' Lin"

    assessment = await db_session.get(HealthAssessment, result["assessment_ids"][0])
    assert assessment is not None
    assert assessment.score == 35.5
    assert assessment.status == "NOT_READY"

    alert = await db_session.get(HealthAlert, result["alert_ids"][0])
    assert alert is not None
    assert alert.severity == "CRITICAL"

    turn = await db_session.get(AssistantTurn, result["assistant_turn_id"])
    assert turn is not None
    assert "NOT_READY" in turn.transcript


@pytest.mark.asyncio
async def test_seed_multi_crew_hypercapnia(db_session: AsyncSession):
    result = await ScenarioSeedService.seed_scenario(
        db_session, "SIM-ECLSS-HYPERCAPNIA-003", reset_existing=True
    )
    assert result["success"] is True
    assert len(result["crew_member_ids"]) == 2
    assert len(result["assessment_ids"]) == 2

    # Check that both members have assessments
    assessments = (
        await db_session.execute(
            select(HealthAssessment).where(HealthAssessment.mission_id == result["mission_id"])
        )
    ).scalars().all()
    assert len(assessments) == 2
    member_ids = {a.crew_member_id for a in assessments}
    assert len(member_ids) == 2


@pytest.mark.asyncio
async def test_seed_idempotency_and_reset(db_session: AsyncSession):
    # Seed once
    res1 = await ScenarioSeedService.seed_scenario(db_session, "SIM-EVA-INJURY-002")
    assert res1["success"] is True

    # Seed again without reset (should enrich or reuse mission)
    res2 = await ScenarioSeedService.seed_scenario(db_session, "SIM-EVA-INJURY-002")
    assert res2["success"] is True

    # Reset all simulation data
    cleared = await ScenarioSeedService.reset_all_simulation_data(db_session)
    assert cleared >= 1

    # Verify mission is deleted
    missions = (
        await db_session.execute(
            select(Mission).where(Mission.name == "Artemis III Polar Exploration")
        )
    ).scalars().all()
    assert len(missions) == 0


@pytest.mark.asyncio
async def test_seed_all_scenarios(db_session: AsyncSession):
    results = await ScenarioSeedService.seed_all_scenarios(db_session, reset_existing=True)
    assert len(results) == 4
    for r in results:
        assert r["success"] is True


@pytest.mark.asyncio
async def test_seed_invalid_scenario_id(db_session: AsyncSession):
    with pytest.raises((RuntimeError, ValueError)):
        await ScenarioSeedService.seed_scenario(db_session, "INVALID_SCENARIO_XYZ")


# ==========================================
# 3. BE-011: REST API Integration Tests
# ==========================================

@pytest.mark.asyncio
async def test_api_list_scenarios(client: AsyncClient):
    response = await client.get("/api/scenarios")
    assert response.status_code == 200
    data = response.json()
    assert isinstance(data, list)
    assert len(data) == 4

    item = data[0]
    assert "scenario_id" in item
    assert "scenario_name" in item
    assert "description" in item
    assert "mission_phase" in item
    assert "target_hazard" in item
    assert "clinical_category" in item
    assert "severity" in item
    assert "primary_astronaut" in item
    assert "expected_score" in item
    assert "expected_status" in item


@pytest.mark.asyncio
async def test_api_get_scenario_detail(client: AsyncClient):
    response = await client.get("/api/scenarios/SIM-EVA-FATIGUE-001")
    assert response.status_code == 200
    data = response.json()
    assert data["metadata"]["scenario_id"] == "SIM-EVA-FATIGUE-001"
    assert data["mission"]["name"] == "Artemis III Polar Exploration"
    assert len(data["crew_members"]) == 1
    assert data["crew_members"][0]["name"] == "Commander Maya 'Nova' Lin"
    assert len(data["assessments"]) == 1
    assert data["assessments"][0]["score"] == 35.5


@pytest.mark.asyncio
async def test_api_get_scenario_not_found(client: AsyncClient):
    response = await client.get("/api/scenarios/NON_EXISTENT")
    assert response.status_code == 404
    data = response.json()
    assert "detail" in data
    assert "not found" in data["detail"].lower()


@pytest.mark.asyncio
async def test_api_apply_scenario(client: AsyncClient):
    payload = {"reset_existing": True, "activate_mission": True}
    response = await client.post("/api/scenarios/SIM-EVA-FATIGUE-001/apply", json=payload)
    assert response.status_code == 201
    data = response.json()
    assert data["success"] is True
    assert data["scenario_id"] == "SIM-EVA-FATIGUE-001"
    assert "mission_id" in data
    assert "crew_id" in data
    assert len(data["crew_member_ids"]) == 1
    assert len(data["assessment_ids"]) == 1
    assert len(data["alert_ids"]) == 1
    assert len(data["notification_ids"]) == 1
    assert data["assistant_turn_id"] is not None


@pytest.mark.asyncio
async def test_api_apply_scenario_not_found(client: AsyncClient):
    response = await client.post("/api/scenarios/NON_EXISTENT_SCENARIO/apply", json={})
    assert response.status_code == 404


@pytest.mark.asyncio
async def test_api_reset_scenarios(client: AsyncClient):
    # First apply a scenario to ensure records exist
    await client.post("/api/scenarios/SIM-EVA-FATIGUE-001/apply", json={})

    # Reset
    response = await client.post("/api/scenarios/reset")
    assert response.status_code == 200
    data = response.json()
    assert data["success"] is True
    assert "cleared_scenarios_count" in data
    assert data["cleared_scenarios_count"] >= 1
