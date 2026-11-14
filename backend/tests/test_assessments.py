from __future__ import annotations
import pytest
from httpx import AsyncClient


@pytest.fixture
async def setup_mission_and_member(client: AsyncClient):
    # Setup mission
    m_res = await client.post(
        "/api/missions",
        json={
            "name": "Artemis Test Mission",
            "phase": "LUNAR_SURFACE",
            "duration_days": 14,
            "comm_delay_sec": 2,
            "status": "ACTIVE",
        },
    )
    mission_id = m_res.json()["id"]

    # Setup crew
    c_res = await client.post(
        "/api/crews",
        json={
            "name": "Bravo Team",
            "callsign": "BRAVO",
            "mission_type": "EVA",
            "mission_id": mission_id,
        },
    )
    crew_id = c_res.json()["id"]

    # Setup member
    mem_res = await client.post(
        "/api/crew-members",
        json={
            "name": "Dr. Mark Thorne",
            "callsign": "THORNE",
            "role": "MISSION_SPECIALIST",
            "crew_id": crew_id,
            "baselines": {
                "resting_heart_rate": 65,
                "blood_pressure_systolic": 115,
                "blood_pressure_diastolic": 75,
                "target_sleep_hours": 8.0,
            },
        },
    )
    member_id = mem_res.json()["id"]
    return mission_id, member_id


@pytest.mark.asyncio
async def test_eva_assessment_scoring_nominal_and_caution(
    client: AsyncClient, setup_mission_and_member
):
    mission_id, member_id = setup_mission_and_member

    # 1. Nominal EVA check -> READY
    nominal_payload = {
        "crew_member_id": member_id,
        "mission_id": mission_id,
        "systolic_bp": 120,
        "diastolic_bp": 78,
        "heart_rate": 66,
        "sleep_last_24h": 7.5,
        "sleep_last_48h": 15.0,
        "recent_radiation_msv": 0.2,
        "joint_musculoskeletal_pain": False,
        "ear_fullness_sinus_block": False,
    }
    res = await client.post("/api/assessments/eva", json=nominal_payload)
    assert res.status_code == 201, res.text
    data = res.json()
    assert data["status"] == "READY"
    assert data["score"] >= 85.0
    assert len(data["limiting_factors"]) == 0

    # 2. Sinus block -> forced NOT_READY
    sinus_payload = {
        "crew_member_id": member_id,
        "mission_id": mission_id,
        "systolic_bp": 122,
        "diastolic_bp": 80,
        "heart_rate": 70,
        "sleep_last_24h": 7.0,
        "sleep_last_48h": 14.5,
        "recent_radiation_msv": 0.2,
        "joint_musculoskeletal_pain": False,
        "ear_fullness_sinus_block": True,
    }
    res = await client.post("/api/assessments/eva", json=sinus_payload)
    assert res.status_code == 201, res.text
    data = res.json()
    assert data["status"] == "NOT_READY"
    assert any("sinus block" in f.lower() for f in data["limiting_factors"])

    # 3. Sub-optimal sleep (5.5h) -> CAUTION
    sleep_caution_payload = {
        "crew_member_id": member_id,
        "mission_id": mission_id,
        "systolic_bp": 120,
        "diastolic_bp": 78,
        "heart_rate": 68,
        "sleep_last_24h": 5.5,
        "sleep_last_48h": 12.0,
        "recent_radiation_msv": 0.1,
        "joint_musculoskeletal_pain": False,
        "ear_fullness_sinus_block": False,
    }
    res = await client.post("/api/assessments/eva", json=sleep_caution_payload)
    assert res.status_code == 201, res.text
    data = res.json()
    assert data["status"] == "CAUTION"


@pytest.mark.asyncio
async def test_daily_health_scoring_and_sans(
    client: AsyncClient, setup_mission_and_member
):
    mission_id, member_id = setup_mission_and_member

    # Daily with SANS symptoms
    sans_payload = {
        "crew_member_id": member_id,
        "mission_id": mission_id,
        "systolic_bp": 130,
        "diastolic_bp": 84,
        "heart_rate": 72,
        "blood_glucose": 95.0,
        "body_temperature": 36.8,
        "sleep_hours": 7.0,
        "mood_score": 6,
        "symptoms": ["visual_blurring", "head_fullness"],
    }
    res = await client.post("/api/assessments/daily", json=sans_payload)
    assert res.status_code == 201, res.text
    data = res.json()
    assert "SANS_NEURO_OCULAR" in data["hrp_risk_tags"]
    assert any("sans" in f.lower() for f in data["limiting_factors"])


@pytest.mark.asyncio
async def test_fatigue_and_summary(
    client: AsyncClient, setup_mission_and_member
):
    mission_id, member_id = setup_mission_and_member

    fatigue_payload = {
        "crew_member_id": member_id,
        "mission_id": mission_id,
        "sleep_hours_logged": 4.0,  # 4h sleep debt (baseline target is 8.0)
        "sleep_quality_rating": 3,
        "subjective_fatigue": 8,
        "reaction_time_ms": 520,
    }
    res = await client.post("/api/assessments/fatigue", json=fatigue_payload)
    assert res.status_code == 201, res.text
    data = res.json()
    assert data["status"] in ("CAUTION", "NOT_READY")

    # Check query historical assessments
    res = await client.get(f"/api/assessments?crew_member_id={member_id}")
    assert res.status_code == 200
    assert len(res.json()) >= 1

    # Check assessment summary
    res = await client.get(f"/api/assessments/summary/{member_id}")
    assert res.status_code == 200
    summary = res.json()
    assert summary["crew_member_id"] == member_id
    assert summary["latest_fatigue"] is not None
    assert summary["overall_status"] in ("NOMINAL", "ADVISORY", "CRITICAL")

