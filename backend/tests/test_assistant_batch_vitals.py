from __future__ import annotations
import pytest
from httpx import AsyncClient
from app.assistant.vital_extractor import (
    extract_vitals_from_natural_language,
    format_verbal_vitals_summary,
    is_submission_intent,
    is_checkup_initiation,
)
from app.schemas.assistant import ActionType


@pytest.fixture
async def setup_batch_vitals_context(client: AsyncClient):
    m_res = await client.post(
        "/api/missions",
        json={
            "name": "Batch Vitals Test Mission",
            "phase": "MARS_TRANSIT",
            "duration_days": 200,
            "comm_delay_sec": 120,
            "status": "ACTIVE",
        },
    )
    mission_id = m_res.json()["id"]

    c_res = await client.post(
        "/api/crews",
        json={
            "name": "Ares Transit Crew",
            "callsign": "ARES-1",
            "mission_type": "DEEP_SPACE_TRANSIT",
            "mission_id": mission_id,
        },
    )
    crew_id = c_res.json()["id"]

    mem_res = await client.post(
        "/api/crew-members",
        json={
            "name": "Dr. Mae Jemison",
            "callsign": "JEMISON",
            "role": "MISSION_SPECIALIST",
            "crew_id": crew_id,
            "baselines": {
                "resting_heart_rate": 62,
                "blood_pressure_systolic": 115,
                "blood_pressure_diastolic": 75,
                "target_sleep_hours": 8.0,
            },
        },
    )
    member_id = mem_res.json()["id"]
    return mission_id, member_id


# ---------------------------------------------------------------------------
# Unit Tests for Vital Extractor
# ---------------------------------------------------------------------------
def test_unit_extract_compound_vitals():
    text = "I slept for 7.5 hours, resting pulse is 64, and blood pressure is 118 over 76."
    payload = extract_vitals_from_natural_language(text)
    assert payload is not None
    assert payload.sleep_hours == 7.5
    assert payload.heart_rate == 64
    assert payload.systolic_bp == 118
    assert payload.diastolic_bp == 76
    assert payload.body_temperature is None
    assert payload.blood_glucose is None
    assert payload.symptoms == []

    summary = format_verbal_vitals_summary(payload)
    assert "resting pulse 64 bpm" in summary
    assert "blood pressure 118/76 mmHg" in summary
    assert "7.5 hours of sleep" in summary


def test_unit_extract_temp_and_glucose():
    text = "Blood glucose 95 and temp 37.1"
    payload = extract_vitals_from_natural_language(text)
    assert payload is not None
    assert payload.blood_glucose == 95
    assert payload.body_temperature == 37.1
    assert payload.heart_rate is None

    text2 = "Heart rate 72 bpm and temperature 36.8 celsius"
    payload2 = extract_vitals_from_natural_language(text2)
    assert payload2 is not None
    assert payload2.heart_rate == 72
    assert payload2.body_temperature == 36.8


def test_unit_extract_symptoms_with_negation():
    # Negated symptoms should NOT be extracted
    assert extract_vitals_from_natural_language("No symptoms today") is None
    assert extract_vitals_from_natural_language("Denies headache and nausea") is None

    # Positive symptoms should be extracted
    payload = extract_vitals_from_natural_language("Mild headache and nausea reported")
    assert payload is not None
    assert "headache" in payload.symptoms
    assert "nausea" in payload.symptoms


def test_unit_intent_helpers():
    assert is_submission_intent("submit assessment")
    assert is_submission_intent("submit daily assessment")
    assert is_submission_intent("finalize checkup")
    assert is_submission_intent("submit form")
    assert not is_submission_intent("what is my status")

    assert is_checkup_initiation("start daily checkup")
    assert is_checkup_initiation("daily checkup")
    assert not is_checkup_initiation("explain eva clearance")


# ---------------------------------------------------------------------------
# Integration API Tests for Assistant Chat
# ---------------------------------------------------------------------------
@pytest.mark.asyncio
async def test_extract_compound_vitals_multi_metric(
    client: AsyncClient, setup_batch_vitals_context
):
    mission_id, member_id = setup_batch_vitals_context

    res = await client.post(
        "/api/assistant/chat",
        json={
            "crew_member_id": member_id,
            "mission_id": mission_id,
            "message": "I slept for 7.5 hours, resting pulse is 64, and blood pressure is 118 over 76.",
        },
    )
    assert res.status_code == 200, res.text
    data = res.json()

    assert data["status_summary"] == "NOMINAL"
    assert "64 bpm" in data["reply"]
    assert "118/76 mmHg" in data["reply"]
    assert "7.5 hours of sleep" in data["reply"]

    actions = data["tool_actions"]
    assert len(actions) == 1
    action = actions[0]
    assert action["action"] == ActionType.BATCH_RECORD_VITALS.value
    assert action["target"] == "/assessments/daily"
    payload = action["payload"]
    assert payload["heart_rate"] == 64
    assert payload["systolic_bp"] == 118
    assert payload["diastolic_bp"] == 76
    assert payload["sleep_hours"] == 7.5


@pytest.mark.asyncio
async def test_extract_compound_vitals_temperature_glucose(
    client: AsyncClient, setup_batch_vitals_context
):
    mission_id, member_id = setup_batch_vitals_context

    # 1. Glucose and Temp
    res1 = await client.post(
        "/api/assistant/chat",
        json={
            "crew_member_id": member_id,
            "mission_id": mission_id,
            "message": "Blood glucose 95 and temp 37.1",
        },
    )
    assert res1.status_code == 200, res1.text
    d1 = res1.json()
    assert d1["tool_actions"][0]["action"] == ActionType.BATCH_RECORD_VITALS.value
    p1 = d1["tool_actions"][0]["payload"]
    assert p1["blood_glucose"] == 95
    assert p1["body_temperature"] == 37.1

    # 2. HR and Celsius Temp
    res2 = await client.post(
        "/api/assistant/chat",
        json={
            "crew_member_id": member_id,
            "mission_id": mission_id,
            "message": "Heart rate 72 bpm and temperature 36.8 celsius",
        },
    )
    assert res2.status_code == 200, res2.text
    d2 = res2.json()
    assert d2["tool_actions"][0]["action"] == ActionType.BATCH_RECORD_VITALS.value
    p2 = d2["tool_actions"][0]["payload"]
    assert p2["heart_rate"] == 72
    assert p2["body_temperature"] == 36.8


@pytest.mark.asyncio
async def test_submit_assessment_intent(
    client: AsyncClient, setup_batch_vitals_context
):
    mission_id, member_id = setup_batch_vitals_context

    submission_queries = [
        "submit assessment",
        "submit daily assessment",
        "finalize checkup",
        "submit form",
    ]

    for q in submission_queries:
        res = await client.post(
            "/api/assistant/chat",
            json={
                "crew_member_id": member_id,
                "mission_id": mission_id,
                "message": q,
            },
        )
        assert res.status_code == 200, res.text
        data = res.json()
        assert data["status_summary"] == "SUBMITTING"
        assert "submitting daily health assessment" in data["reply"].lower()
        actions = data["tool_actions"]
        assert len(actions) == 1
        assert actions[0]["action"] == ActionType.SUBMIT_ASSESSMENT.value
        assert actions[0]["target"] == "/assessments/daily"
        assert actions[0]["payload"]["trigger"] == "voice_submission"


@pytest.mark.asyncio
async def test_checkup_conversation_flow(
    client: AsyncClient, setup_batch_vitals_context
):
    mission_id, member_id = setup_batch_vitals_context

    # Turn 1: Initiate Daily Checkup Protocol
    t1_res = await client.post(
        "/api/assistant/chat",
        json={
            "crew_member_id": member_id,
            "mission_id": mission_id,
            "message": "Start daily checkup",
        },
    )
    assert t1_res.status_code == 200, t1_res.text
    t1_data = t1_res.json()
    assert t1_data["status_summary"] == "CHECKUP_STEP_1"
    assert "Step 1: Circadian & Mood" in t1_data["reply"]
    assert t1_data["tool_actions"][0]["action"] == ActionType.NAVIGATE.value
    assert t1_data["tool_actions"][0]["payload"]["checkup_step"] == 1

    # Turn 2: Provide Sleep and Mood -> Advances to Step 2
    t2_res = await client.post(
        "/api/assistant/chat",
        json={
            "crew_member_id": member_id,
            "mission_id": mission_id,
            "message": "I slept for 7.5 hours and my mood is 8",
        },
    )
    assert t2_res.status_code == 200, t2_res.text
    t2_data = t2_res.json()
    assert t2_data["status_summary"] == "CHECKUP_STEP_2"
    assert "Step 2: Resting Telemetry" in t2_data["reply"]
    actions2 = t2_data["tool_actions"]
    # Should have BATCH_RECORD_VITALS and NAVIGATE
    vitals_act2 = next(a for a in actions2 if a["action"] == ActionType.BATCH_RECORD_VITALS.value)
    assert vitals_act2["payload"]["sleep_hours"] == 7.5
    assert vitals_act2["payload"]["mood_score"] == 8

    # Turn 3: Provide Resting Telemetry -> Advances to Step 3
    t3_res = await client.post(
        "/api/assistant/chat",
        json={
            "crew_member_id": member_id,
            "mission_id": mission_id,
            "message": "Resting pulse is 68, BP 118 over 76, temperature 36.6, glucose 92",
        },
    )
    assert t3_res.status_code == 200, t3_res.text
    t3_data = t3_res.json()
    assert t3_data["status_summary"] == "CHECKUP_STEP_3"
    assert "Step 3: Spaceflight Symptoms" in t3_data["reply"]
    actions3 = t3_data["tool_actions"]
    vitals_act3 = next(a for a in actions3 if a["action"] == ActionType.BATCH_RECORD_VITALS.value)
    assert vitals_act3["payload"]["heart_rate"] == 68
    assert vitals_act3["payload"]["systolic_bp"] == 118
    assert vitals_act3["payload"]["diastolic_bp"] == 76
    assert vitals_act3["payload"]["body_temperature"] == 36.6
    assert vitals_act3["payload"]["blood_glucose"] == 92

    # Turn 4: Report Symptoms -> Concludes Wizard
    t4_res = await client.post(
        "/api/assistant/chat",
        json={
            "crew_member_id": member_id,
            "mission_id": mission_id,
            "message": "No symptoms today, feeling nominal",
        },
    )
    assert t4_res.status_code == 200, t4_res.text
    t4_data = t4_res.json()
    assert t4_data["status_summary"] == "READY_TO_SUBMIT"
    assert "submit assessment" in t4_data["reply"].lower()

    # Turn 5: Voice Submission
    t5_res = await client.post(
        "/api/assistant/chat",
        json={
            "crew_member_id": member_id,
            "mission_id": mission_id,
            "message": "Submit assessment",
        },
    )
    assert t5_res.status_code == 200, t5_res.text
    t5_data = t5_res.json()
    assert t5_data["status_summary"] == "SUBMITTING"
    assert t5_data["tool_actions"][0]["action"] == ActionType.SUBMIT_ASSESSMENT.value
