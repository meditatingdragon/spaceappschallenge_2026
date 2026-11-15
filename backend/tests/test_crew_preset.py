from __future__ import annotations
import uuid
import pytest
from httpx import AsyncClient
from sqlalchemy.ext.asyncio import AsyncSession
from app.models.roster import CrewMember, Mission
from app.models.assessment import HealthAssessment


@pytest.mark.asyncio
async def test_get_telemetry_preset_success(client: AsyncClient):
    # 1. Create a crew member with custom baselines via API
    create_payload = {
        "name": "Commander Bob Ferguson",
        "callsign": "ARES-1",
        "role": "COMMANDER",
        "baselines": {
            "resting_heart_rate": 62,
            "blood_pressure_systolic": 118,
            "blood_pressure_diastolic": 76,
            "target_sleep_hours": 7.5,
        },
    }
    create_res = await client.post("/api/crew-members", json=create_payload)
    assert create_res.status_code == 201, create_res.text
    member = create_res.json()
    member_id = member["id"]

    # 2. Fetch baseline telemetry preset
    preset_res = await client.get(f"/api/crew-members/{member_id}/telemetry-preset")
    assert preset_res.status_code == 200, preset_res.text
    data = preset_res.json()

    assert data["crew_member_id"] == member_id
    assert data["crew_member_name"] == "Commander Bob Ferguson"
    assert data["source"] == "ASTRONAUT_BASELINE_TELEMETRY"

    vitals = data["preset_vitals"]
    assert vitals["heart_rate"] == 62
    assert vitals["systolic_bp"] == 118
    assert vitals["diastolic_bp"] == 76
    assert vitals["sleep_hours"] == 7.5
    # Standard nominal defaults for vitals not in BaselinesSchema
    assert vitals["body_temperature"] == 36.8
    assert vitals["blood_glucose"] == 95
    assert vitals["mood_score"] == 8


@pytest.mark.asyncio
async def test_get_telemetry_preset_fallback_defaults(client: AsyncClient, db_session: AsyncSession):
    # Create crew member directly in DB with empty baselines dict
    member = CrewMember(
        name="Specialist Maya Lin",
        callsign="NOVA-4",
        role="MISSION_SPECIALIST",
        baselines={},
    )
    db_session.add(member)
    await db_session.commit()
    await db_session.refresh(member)

    # Fetch baseline telemetry preset
    preset_res = await client.get(f"/api/crew-members/{member.id}/telemetry-preset")
    assert preset_res.status_code == 200, preset_res.text
    data = preset_res.json()

    assert data["crew_member_id"] == str(member.id)
    assert data["crew_member_name"] == "Specialist Maya Lin"
    assert data["source"] == "ASTRONAUT_BASELINE_TELEMETRY"

    vitals = data["preset_vitals"]
    # Fallback spaceflight nominal defaults:
    # HR: 65, Systolic: 120, Diastolic: 80, Temp: 36.8, Glucose: 95, Sleep: 8.0, Mood: 8
    assert vitals["heart_rate"] == 65
    assert vitals["systolic_bp"] == 120
    assert vitals["diastolic_bp"] == 80
    assert vitals["body_temperature"] == 36.8
    assert vitals["blood_glucose"] == 95
    assert vitals["sleep_hours"] == 8.0
    assert vitals["mood_score"] == 8


@pytest.mark.asyncio
async def test_get_telemetry_preset_not_found(client: AsyncClient):
    random_uuid = str(uuid.uuid4())
    res = await client.get(f"/api/crew-members/{random_uuid}/telemetry-preset")
    assert res.status_code == 404
    detail = res.json()["detail"]
    assert f"Crew member with ID {random_uuid} not found" in detail


@pytest.mark.asyncio
async def test_get_telemetry_preset_latest_nominal(client: AsyncClient, db_session: AsyncSession):
    # 1. Create a Mission and Crew Member
    mission = Mission(
        name="Artemis Base Alpha",
        phase="LUNAR_SURFACE",
        duration_days=60,
        comm_delay_sec=3,
        status="ACTIVE",
    )
    db_session.add(mission)
    await db_session.commit()
    await db_session.refresh(mission)

    member = CrewMember(
        name="Flight Engineer Dave Miller",
        callsign="VANGUARD-2",
        role="FLIGHT_ENGINEER",
        baselines={
            "resting_heart_rate": 60,
            "blood_pressure_systolic": 115,
            "blood_pressure_diastolic": 75,
            "target_sleep_hours": 8.0,
        },
    )
    db_session.add(member)
    await db_session.commit()
    await db_session.refresh(member)

    # 2. Query with mode=latest_nominal when no assessment exists -> falls back to baseline
    res_no_assessment = await client.get(f"/api/crew-members/{member.id}/telemetry-preset?mode=latest_nominal")
    assert res_no_assessment.status_code == 200
    data_no_assessment = res_no_assessment.json()
    assert data_no_assessment["preset_vitals"]["heart_rate"] == 60
    assert data_no_assessment["source"] == "ASTRONAUT_BASELINE_TELEMETRY"

    # 3. Add a nominal Daily Health Assessment for this member
    assessment = HealthAssessment(
        crew_member_id=member.id,
        mission_id=mission.id,
        assessment_type="DAILY",
        metrics={
            "heart_rate": 68,
            "systolic_bp": 122,
            "diastolic_bp": 78,
            "body_temperature": 37.0,
            "blood_glucose": 98,
            "sleep_hours": 7.8,
            "mood_score": 9,
        },
        score=95.0,
        status="NOMINAL",
        limiting_factors=[],
        hrp_risk_tags=[],
    )
    db_session.add(assessment)
    await db_session.commit()

    # 4. Query with mode=latest_nominal
    res_nominal = await client.get(f"/api/crew-members/{member.id}/telemetry-preset?mode=latest_nominal")
    assert res_nominal.status_code == 200
    data_nominal = res_nominal.json()
    assert data_nominal["source"] == "LATEST_NOMINAL_TELEMETRY"
    vitals = data_nominal["preset_vitals"]
    assert vitals["heart_rate"] == 68
    assert vitals["systolic_bp"] == 122
    assert vitals["diastolic_bp"] == 78
    assert vitals["body_temperature"] == 37.0
    assert vitals["blood_glucose"] == 98
    assert vitals["sleep_hours"] == 7.8
    assert vitals["mood_score"] == 9
