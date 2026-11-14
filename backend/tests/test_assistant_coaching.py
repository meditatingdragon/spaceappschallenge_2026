from __future__ import annotations
import pytest
from httpx import AsyncClient


@pytest.fixture
async def setup_coaching_context(client: AsyncClient):
    m_res = await client.post(
        "/api/missions",
        json={
            "name": "Coaching Test Mission",
            "phase": "MARS_SURFACE",
            "duration_days": 500,
            "comm_delay_sec": 600,
            "status": "ACTIVE",
        },
    )
    mission_id = m_res.json()["id"]

    c_res = await client.post(
        "/api/crews",
        json={
            "name": "Mars Surface Habitat Crew",
            "callsign": "HAB-1",
            "mission_type": "SURFACE_BASE",
            "mission_id": mission_id,
        },
    )
    crew_id = c_res.json()["id"]

    mem_res = await client.post(
        "/api/crew-members",
        json={
            "name": "Commander John Glenn",
            "callsign": "GLENN",
            "role": "COMMANDER",
            "crew_id": crew_id,
            "baselines": {
                "resting_heart_rate": 60,
                "blood_pressure_systolic": 118,
                "blood_pressure_diastolic": 76,
                "target_sleep_hours": 8.0,
            },
        },
    )
    member_id = mem_res.json()["id"]
    return mission_id, member_id


@pytest.mark.asyncio
async def test_assistant_coaching_multi_turn_flow(
    client: AsyncClient, setup_coaching_context
):
    mission_id, member_id = setup_coaching_context

    # Turn 1: Initiate Tonometry Guidance
    res1 = await client.post(
        "/api/assistant/chat",
        json={
            "crew_member_id": member_id,
            "mission_id": mission_id,
            "message": "Walk me through tonometry measurement",
        },
    )
    assert res1.status_code == 200, res1.text
    d1 = res1.json()
    assert "Step 1 of 5" in d1["reply"]
    actions1 = d1["tool_actions"]
    assert len(actions1) == 1
    assert actions1[0]["action"] == "COACHING_MODE"
    assert actions1[0]["payload"]["vital_type"] == "tonometry_iop"
    assert actions1[0]["payload"]["step_number"] == 1
    assert actions1[0]["payload"]["total_steps"] == 5

    # Turn 2: Advance to Step 2
    res2 = await client.post(
        "/api/assistant/chat",
        json={
            "crew_member_id": member_id,
            "mission_id": mission_id,
            "message": "Probe loaded, ready for next step",
        },
    )
    assert res2.status_code == 200, res2.text
    d2 = res2.json()
    assert "Step 2 of 5" in d2["reply"]
    actions2 = d2["tool_actions"]
    assert len(actions2) == 1
    assert actions2[0]["action"] == "COACHING_MODE"
    assert actions2[0]["payload"]["step_number"] == 2

    # Turn 3: Repeat Step 2
    res3 = await client.post(
        "/api/assistant/chat",
        json={
            "crew_member_id": member_id,
            "mission_id": mission_id,
            "message": "Repeat that step please",
        },
    )
    assert res3.status_code == 200, res3.text
    d3 = res3.json()
    assert "Repeating Step 2 of 5" in d3["reply"]
    assert d3["tool_actions"][0]["payload"]["step_number"] == 2


@pytest.mark.asyncio
async def test_assistant_coaching_timed_step(
    client: AsyncClient, setup_coaching_context
):
    mission_id, member_id = setup_coaching_context

    # Start orthostatic guidance - Step 1 has timed_seconds = 300
    res = await client.post(
        "/api/assistant/chat",
        json={
            "crew_member_id": member_id,
            "mission_id": mission_id,
            "message": "Guide me through orthostatic stand test",
        },
    )
    assert res.status_code == 200, res.text
    data = res.json()
    actions = data["tool_actions"]
    assert len(actions) == 1
    assert actions[0]["action"] == "COACHING_MODE"
    assert actions[0]["payload"]["vital_type"] == "orthostatic_stand_test"
    assert actions[0]["payload"]["timed_seconds"] == 300


@pytest.mark.asyncio
async def test_spoken_numeric_vital_extraction(
    client: AsyncClient, setup_coaching_context
):
    mission_id, member_id = setup_coaching_context

    # 1. Bilateral IOP extraction with elevation warning
    res_iop = await client.post(
        "/api/assistant/chat",
        json={
            "crew_member_id": member_id,
            "mission_id": mission_id,
            "message": "My tonometry reading: Right eye 23.4, Left eye 22.8",
        },
    )
    assert res_iop.status_code == 200, res_iop.text
    d_iop = res_iop.json()
    assert "Elevated intraocular pressure" in d_iop["reply"]
    assert "SANS" in d_iop["reply"]
    actions_iop = d_iop["tool_actions"]
    assert len(actions_iop) == 1
    assert actions_iop[0]["action"] == "RECORD_VITAL"
    assert actions_iop[0]["payload"]["vital_type"] == "tonometry_iop"
    assert actions_iop[0]["payload"]["data"]["iop_right_eye_mmhg"] == 23.4
    assert actions_iop[0]["payload"]["data"]["iop_left_eye_mmhg"] == 22.8

    # 2. SpO2 extraction
    res_spo2 = await client.post(
        "/api/assistant/chat",
        json={
            "crew_member_id": member_id,
            "mission_id": mission_id,
            "message": "Pulse oximeter reads SpO2 93 percent",
        },
    )
    assert res_spo2.status_code == 200, res_spo2.text
    d_spo2 = res_spo2.json()
    assert "SpO2 at 93.0%" in d_spo2["reply"]
    assert "hypoxia" in d_spo2["reply"].lower() or "hypercapnia" in d_spo2["reply"].lower()
    actions_spo2 = d_spo2["tool_actions"]
    assert len(actions_spo2) == 1
    assert actions_spo2[0]["action"] == "RECORD_VITAL"
    assert actions_spo2[0]["payload"]["vital_type"] == "pulse_oximetry_spo2"
    assert actions_spo2[0]["payload"]["data"]["spo2_percentage"] == 93.0

    # 3. Blood pressure extraction
    res_bp = await client.post(
        "/api/assistant/chat",
        json={
            "crew_member_id": member_id,
            "mission_id": mission_id,
            "message": "Cuff reads 122 over 78",
        },
    )
    assert res_bp.status_code == 200, res_bp.text
    d_bp = res_bp.json()
    assert "122/78 mmHg" in d_bp["reply"]
    actions_bp = d_bp["tool_actions"]
    assert len(actions_bp) == 1
    assert actions_bp[0]["action"] == "RECORD_VITAL"
    assert actions_bp[0]["payload"]["vital_type"] == "blood_pressure"
    assert actions_bp[0]["payload"]["data"]["systolic_bp"] == 122
    assert actions_bp[0]["payload"]["data"]["diastolic_bp"] == 78


@pytest.mark.asyncio
async def test_proactive_symptom_detection_sans(
    client: AsyncClient, setup_coaching_context
):
    mission_id, member_id = setup_coaching_context

    res = await client.post(
        "/api/assistant/chat",
        json={
            "crew_member_id": member_id,
            "mission_id": mission_id,
            "message": "My vision is blurry and I feel head fullness today",
        },
    )
    assert res.status_code == 200, res.text
    data = res.json()
    assert "SANS" in data["reply"]
    assert "rebound tonometry" in data["reply"] or "Ocular Pressure" in data["reply"]
    actions = data["tool_actions"]
    assert len(actions) == 1
    assert actions[0]["action"] == "NAVIGATE"
    assert actions[0]["target"] == "/assessments/daily?protocol=ocular"
