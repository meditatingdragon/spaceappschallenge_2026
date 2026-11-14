from __future__ import annotations
import pytest
from httpx import AsyncClient
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload
from app.models.mission_profile import (
    MissionProfile,
    MissionTask,
    ScheduleEvent,
    SpaceEnvironment,
)
from app.models.roster import Mission


@pytest.mark.asyncio
async def test_orm_models_and_cascade(db_session: AsyncSession):
    # 1. Create Mission with full profile
    mission = Mission(
        name="Artemis IX",
        phase="LUNAR_SURFACE",
        duration_days=30,
        duration_hours=720,
        comm_delay_sec=3,
        status="PLANNED",
    )
    db_session.add(mission)
    await db_session.flush()

    profile = MissionProfile(
        mission_id=mission.id,
        eclss_description="Artemis Base Camp Surface ECLSS",
        mission_locations=["LUNAR_ORBIT", "SHACKLETON_CRATER"],
        cabin_nominal_pressure_kpa=101.3,
        o2_percentage=21.0,
        co2_partial_pressure_mmhg=2.5,
        cabin_temperature_celsius=21.0,
        relative_humidity_percentage=45.0,
    )
    db_session.add(profile)
    await db_session.flush()

    env = SpaceEnvironment(
        profile_id=profile.id,
        surface_location_lat=-89.9,
        surface_location_lon=0.0,
        surface_location_name="Shackleton Rim",
        surface_temperature_kelvin=120.0,
        temperature_gradient_k_per_hr=15.0,
        micrometeoroid_flux=0.002,
        dust_particulate_index=65.0,
        cosmic_radiation_gcr_msv_day=1.2,
        gravity_profile_g=0.166,
    )
    db_session.add(env)

    task = MissionTask(
        profile_id=profile.id,
        task_id="TASK-01",
        title="Deploy Solar Array",
        description="Deploy rim solar power system",
        priority="HIGH",
        estimated_duration_hours=4.5,
        assigned_roles=["COMMANDER", "FLIGHT_ENGINEER"],
        phase="LUNAR_SURFACE",
        order_index=1,
    )
    db_session.add(task)

    event = ScheduleEvent(
        profile_id=profile.id,
        event_id="EVT-01",
        title="EVA 1 Traverse",
        description="Rim geological traverse",
        event_type="EVA",
        severity_risk_level="HAZARDOUS",
        scheduled_met_hours=48.0,
        estimated_duration_hours=6.0,
        requires_pre_objective_screening=True,
        pre_screening_lead_time_hours=24.0,
    )
    db_session.add(event)
    await db_session.commit()

    # 2. Verify relationships load
    res = await db_session.execute(
        select(Mission)
        .where(Mission.id == mission.id)
        .options(
            selectinload(Mission.profile).selectinload(MissionProfile.space_environment),
            selectinload(Mission.profile).selectinload(MissionProfile.tasks),
            selectinload(Mission.profile).selectinload(MissionProfile.schedule_events),
        )
    )
    fetched_mission = res.scalar_one()
    assert fetched_mission is not None
    assert fetched_mission.profile is not None
    assert fetched_mission.profile.space_environment is not None
    assert fetched_mission.profile.space_environment.surface_location_name == "Shackleton Rim"
    assert len(fetched_mission.profile.tasks) == 1
    assert len(fetched_mission.profile.schedule_events) == 1
    assert fetched_mission.profile.duration_hours == 720
    assert fetched_mission.profile.duration_days == 30
    assert fetched_mission.profile.tasks_count == 1
    assert fetched_mission.profile.schedule_events_count == 1

    profile_id = fetched_mission.profile.id

    # 3. Test cascade delete
    await db_session.delete(fetched_mission)
    await db_session.commit()

    deleted_profile = await db_session.get(MissionProfile, profile_id)
    assert deleted_profile is None

    env_res = await db_session.execute(select(SpaceEnvironment).where(SpaceEnvironment.profile_id == profile_id))
    assert env_res.scalar_one_or_none() is None

    tasks_res = await db_session.execute(select(MissionTask).where(MissionTask.profile_id == profile_id))
    assert len(list(tasks_res.scalars().all())) == 0

    events_res = await db_session.execute(select(ScheduleEvent).where(ScheduleEvent.profile_id == profile_id))
    assert len(list(events_res.scalars().all())) == 0


@pytest.mark.asyncio
async def test_create_mission_with_full_profile_api(client: AsyncClient):
    payload = {
        "name": "Artemis X Base Camp",
        "phase": "LUNAR_SURFACE",
        "duration_hours": 360,
        "comm_delay_sec": 3,
        "space_environment": {
            "surface_location_lat": -89.5,
            "surface_location_lon": 10.2,
            "surface_location_name": "Connecting Ridge",
            "surface_temperature_kelvin": 150.0,
            "temperature_gradient_k_per_hr": 20.0,
            "micrometeoroid_flux": 0.001,
            "dust_particulate_index": 45.0,
            "cosmic_radiation_gcr_msv_day": 1.1,
            "gravity_profile_g": 0.166,
        },
        "tasks": [
            {
                "task_id": "TSK-01",
                "title": "Hab Module Inspection",
                "priority": "HIGH",
                "estimated_duration_hours": 3.0,
                "assigned_roles": ["COMMANDER"],
                "phase": "LUNAR_SURFACE",
                "order_index": 0,
            }
        ],
        "schedule_events": [
            {
                "event_id": "EVT-01",
                "title": "Initial EVA",
                "event_type": "EVA",
                "severity_risk_level": "ELEVATED",
                "scheduled_met_hours": 24.0,
                "estimated_duration_hours": 5.0,
                "requires_pre_objective_screening": True,
                "pre_screening_lead_time_hours": 12.0,
            }
        ],
        "eclss": {
            "eclss_description": "Advanced Regenerative ECLSS",
            "mission_locations": ["LUNAR_SURFACE"],
            "cabin_nominal_pressure_kpa": 101.3,
            "o2_percentage": 21.0,
            "co2_partial_pressure_mmhg": 2.0,
            "cabin_temperature_celsius": 22.0,
            "relative_humidity_percentage": 50.0,
        },
    }

    res = await client.post("/api/missions", json=payload)
    assert res.status_code == 201, res.text
    data = res.json()
    assert data["name"] == "Artemis X Base Camp"
    assert data["duration_hours"] == 360
    assert data["duration_days"] == 15  # ceil(360 / 24) = 15
    assert data["profile"] is not None
    assert data["profile"]["eclss_description"] == "Advanced Regenerative ECLSS"
    assert data["profile"]["space_environment"]["surface_location_name"] == "Connecting Ridge"
    assert len(data["profile"]["tasks"]) == 1
    assert len(data["profile"]["schedule_events"]) == 1

    mission_id = data["id"]

    # Test GET profile
    get_res = await client.get(f"/api/missions/{mission_id}/profile")
    assert get_res.status_code == 200, get_res.text
    prof_data = get_res.json()
    assert prof_data["duration_hours"] == 360
    assert prof_data["tasks_count"] == 1
    assert prof_data["schedule_events_count"] == 1
    assert prof_data["space_environment"]["gravity_profile_g"] == 0.166

    # Test PUT profile update
    update_payload = {
        "duration_hours": 480,
        "space_environment": {
            "surface_location_lat": -89.5,
            "surface_location_lon": 10.2,
            "surface_location_name": "Updated Connecting Ridge",
            "surface_temperature_kelvin": 160.0,
            "temperature_gradient_k_per_hr": 18.0,
            "micrometeoroid_flux": 0.0015,
            "dust_particulate_index": 50.0,
            "cosmic_radiation_gcr_msv_day": 1.15,
            "gravity_profile_g": 0.166,
        },
        "eclss": {
            "eclss_description": "Updated ECLSS Spec",
            "mission_locations": ["LUNAR_SURFACE", "HAB_1"],
            "cabin_nominal_pressure_kpa": 102.0,
            "o2_percentage": 21.5,
            "co2_partial_pressure_mmhg": 1.8,
            "cabin_temperature_celsius": 23.0,
            "relative_humidity_percentage": 48.0,
        },
    }
    put_res = await client.put(f"/api/missions/{mission_id}/profile", json=update_payload)
    assert put_res.status_code == 200, put_res.text
    updated = put_res.json()
    assert updated["duration_hours"] == 480
    assert updated["duration_days"] == 20  # ceil(480 / 24) = 20
    assert updated["eclss_description"] == "Updated ECLSS Spec"
    assert updated["space_environment"]["surface_location_name"] == "Updated Connecting Ridge"


@pytest.mark.asyncio
async def test_validation_errors(client: AsyncClient):
    # Invalid Kelvin <= 0
    bad_payload = {
        "name": "Invalid Mission",
        "phase": "MARS_SURFACE",
        "duration_hours": 100,
        "space_environment": {
            "surface_location_name": "Jezero",
            "surface_temperature_kelvin": -5.0,  # invalid
            "temperature_gradient_k_per_hr": 10.0,
            "micrometeoroid_flux": 0.0,
            "dust_particulate_index": 10.0,
            "cosmic_radiation_gcr_msv_day": 0.5,
            "gravity_profile_g": 0.38,
        },
    }
    res = await client.post("/api/missions", json=bad_payload)
    assert res.status_code == 422

    # Invalid gravity > 2.0
    bad_payload2 = {
        "name": "Invalid Mission 2",
        "phase": "MARS_SURFACE",
        "duration_hours": 100,
        "space_environment": {
            "surface_location_name": "Jezero",
            "surface_temperature_kelvin": 200.0,
            "temperature_gradient_k_per_hr": 10.0,
            "micrometeoroid_flux": 0.0,
            "dust_particulate_index": 10.0,
            "cosmic_radiation_gcr_msv_day": 0.5,
            "gravity_profile_g": 3.5,  # invalid
        },
    }
    res2 = await client.post("/api/missions", json=bad_payload2)
    assert res2.status_code == 422

    # Invalid duration_hours <= 0
    bad_payload3 = {
        "name": "Invalid Mission 3",
        "phase": "MARS_SURFACE",
        "duration_hours": 0,  # invalid
    }
    res3 = await client.post("/api/missions", json=bad_payload3)
    assert res3.status_code == 422


@pytest.mark.asyncio
async def test_legacy_mission_fallback(client: AsyncClient):
    # Create mission using legacy payload
    legacy_payload = {
        "name": "Apollo 18",
        "phase": "LUNAR_ORBIT",
        "duration_days": 10,
        "comm_delay_sec": 2,
    }
    res = await client.post("/api/missions", json=legacy_payload)
    assert res.status_code == 201
    mission_id = res.json()["id"]

    # Querying profile of legacy mission without profile returns 404
    prof_res = await client.get(f"/api/missions/{mission_id}/profile")
    assert prof_res.status_code == 404
