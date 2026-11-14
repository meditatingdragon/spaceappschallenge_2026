from __future__ import annotations
import pytest
from httpx import AsyncClient


@pytest.fixture
async def setup_assistant_context(client: AsyncClient):
    m_res = await client.post(
        "/api/missions",
        json={
            "name": "Lunar Gateway Expedition",
            "phase": "LUNAR_ORBIT",
            "duration_days": 45,
            "comm_delay_sec": 1,
            "status": "ACTIVE",
        },
    )
    mission_id = m_res.json()["id"]

    c_res = await client.post(
        "/api/crews",
        json={
            "name": "Gateway Station Crew",
            "callsign": "GATEWAY-1",
            "mission_type": "ORBITAL_STATION",
            "mission_id": mission_id,
        },
    )
    crew_id = c_res.json()["id"]

    mem_res = await client.post(
        "/api/crew-members",
        json={
            "name": "Commander Ellen Ochoa",
            "callsign": "OCHOA",
            "role": "COMMANDER",
            "crew_id": crew_id,
            "baselines": {
                "resting_heart_rate": 58,
                "blood_pressure_systolic": 116,
                "blood_pressure_diastolic": 74,
                "target_sleep_hours": 8.0,
            },
        },
    )
    member_id = mem_res.json()["id"]
    return mission_id, member_id


@pytest.mark.asyncio
async def test_assistant_chat_eva_intent(
    client: AsyncClient, setup_assistant_context
):
    mission_id, member_id = setup_assistant_context

    # 1. Ask about EVA clearance when no EVA is logged
    chat_payload = {
        "crew_member_id": member_id,
        "mission_id": mission_id,
        "message": "Am I cleared for tomorrow's EVA spacewalk?",
    }
    res = await client.post("/api/assistant/chat", json=chat_payload)
    assert res.status_code == 200, res.text
    data = res.json()
    assert "reply" in data
    assert any(a["action"] == "NAVIGATE" and a["target"] == "/assessments/eva" for a in data["tool_actions"])

    # 2. Submit a READY EVA check
    await client.post(
        "/api/assessments/eva",
        json={
            "crew_member_id": member_id,
            "mission_id": mission_id,
            "systolic_bp": 118,
            "diastolic_bp": 75,
            "heart_rate": 60,
            "sleep_last_24h": 8.0,
            "sleep_last_48h": 16.0,
            "recent_radiation_msv": 0.1,
            "joint_musculoskeletal_pain": False,
            "ear_fullness_sinus_block": False,
        },
    )

    # 3. Ask again about EVA
    res = await client.post("/api/assistant/chat", json=chat_payload)
    assert res.status_code == 200
    data = res.json()
    assert data["status_summary"] == "READY"
    assert "CLEARED" in data["reply"]


@pytest.mark.asyncio
async def test_assistant_chat_hazard_knowledge(
    client: AsyncClient, setup_assistant_context
):
    mission_id, member_id = setup_assistant_context

    res = await client.post(
        "/api/assistant/chat",
        json={
            "crew_member_id": member_id,
            "mission_id": mission_id,
            "message": "What are the SANS microgravity symptoms?",
        },
    )
    assert res.status_code == 200
    data = res.json()
    assert "SANS" in data["reply"] or "Spaceflight Associated Neuro-ocular" in data["reply"]


@pytest.mark.asyncio
async def test_proactive_prompts_and_dialogue_history(
    client: AsyncClient, setup_assistant_context
):
    mission_id, member_id = setup_assistant_context

    # 1. Fetch proactive prompts - expect OVERDUE_DAILY and UPCOMING_EVA
    res = await client.get(f"/api/assistant/prompts/{member_id}")
    assert res.status_code == 200
    prompts = res.json()
    assert len(prompts) >= 1
    types = [p["prompt_type"] for p in prompts]
    assert "OVERDUE_DAILY" in types

    # 2. Submit Daily assessment
    await client.post(
        "/api/assessments/daily",
        json={
            "crew_member_id": member_id,
            "mission_id": mission_id,
            "systolic_bp": 116,
            "diastolic_bp": 74,
            "heart_rate": 58,
            "blood_glucose": 92.0,
            "body_temperature": 36.6,
            "sleep_hours": 8.0,
            "mood_score": 8,
            "symptoms": [],
        },
    )

    # 3. Check proactive prompts again - OVERDUE_DAILY should be cleared
    res = await client.get(f"/api/assistant/prompts/{member_id}")
    assert res.status_code == 200
    types = [p["prompt_type"] for p in res.json()]
    assert "OVERDUE_DAILY" not in types

    # 4. Check dialogue history endpoint
    # Send a message first
    await client.post(
        "/api/assistant/chat",
        json={
            "crew_member_id": member_id,
            "mission_id": mission_id,
            "message": "Status report please.",
        },
    )
    res = await client.get(f"/api/assistant/history/{member_id}")
    assert res.status_code == 200
    history = res.json()
    assert len(history) >= 2  # USER + ASSISTANT
    roles = [h["role"] for h in history]
    assert "USER" in roles
    assert "ASSISTANT" in roles


@pytest.mark.asyncio
async def test_assistant_chat_without_ids(client: AsyncClient):
    # Test sending conversational message without crew_member_id or mission_id
    res = await client.post(
        "/api/assistant/chat",
        json={"message": "Explain radiation hazards in microgravity."},
    )
    assert res.status_code == 200, res.text
    data = res.json()
    assert "reply" in data
    assert len(data["reply"]) > 0

