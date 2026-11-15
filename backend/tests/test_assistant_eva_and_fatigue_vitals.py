from __future__ import annotations
import pytest
from httpx import AsyncClient
from app.assistant.vital_extractor import (
    extract_eva_vitals_from_natural_language,
    extract_fatigue_vitals_from_natural_language,
    format_verbal_eva_summary,
    format_verbal_fatigue_summary,
    has_eva_vitals,
    has_fatigue_vitals,
    is_eva_checkup_initiation,
    is_eva_submission_intent,
    is_fatigue_checkup_initiation,
    is_fatigue_submission_intent,
)
from app.schemas.assistant import ActionType


@pytest.fixture
async def setup_eva_fatigue_context(client: AsyncClient):
    m_res = await client.post(
        "/api/missions",
        json={
            "name": "EVA & Fatigue Test Mission",
            "phase": "LUNAR_SURFACE",
            "duration_days": 30,
            "comm_delay_sec": 5,
            "status": "ACTIVE",
        },
    )
    mission_id = m_res.json()["id"]

    c_res = await client.post(
        "/api/crews",
        json={
            "name": "Artemis Surface Crew",
            "callsign": "ARTEMIS-3",
            "mission_type": "LUNAR_SURFACE",
            "mission_id": mission_id,
        },
    )
    crew_id = c_res.json()["id"]

    mem_res = await client.post(
        "/api/crew-members",
        json={
            "name": "Commander Vance",
            "callsign": "VANCE",
            "role": "COMMANDER",
            "crew_id": crew_id,
            "baselines": {
                "resting_heart_rate": 60,
                "blood_pressure_systolic": 120,
                "blood_pressure_diastolic": 80,
                "target_sleep_hours": 8.0,
            },
        },
    )
    member_id = mem_res.json()["id"]
    return mission_id, member_id


# ---------------------------------------------------------------------------
# 1. Unit Tests for EVA Slot Extractor
# ---------------------------------------------------------------------------

def test_extract_eva_compound_vitals():
    text = (
        "Pre-EVA pulse 64 bpm, blood pressure 118/76, slept 7.5 hours last night, "
        "15.0 hours over the past 48 hours, dosimeter 0.12 mSv, ears clear, no joint pain."
    )
    payload = extract_eva_vitals_from_natural_language(text)
    assert payload is not None
    assert payload.heart_rate == 64
    assert payload.systolic_bp == 118
    assert payload.diastolic_bp == 76
    assert payload.sleep_last_24h == 7.5
    assert payload.sleep_last_48h == 15.0
    assert payload.recent_radiation_msv == 0.12
    assert payload.ear_fullness_sinus_block is False
    assert payload.joint_musculoskeletal_pain is False
    assert has_eva_vitals(payload) is True

    summary = format_verbal_eva_summary(payload, "Vance")
    assert "Pre-EVA pulse 64 bpm" in summary
    assert "BP 118/76 mmHg" in summary
    assert "sleep 7.5 hours" in summary
    assert "48h sleep 15 hours" in summary
    assert "dosimeter 0.12 mSv" in summary
    assert "ear equalization nominal" in summary
    assert "joints nominal" in summary


def test_extract_eva_affirmative_symptoms_and_secondary_vitals():
    text = (
        "Pre-EVA pulse is 74, BP reads 124 over 82, ear fullness detected and shoulder pain. "
        "ROM is 85 percent, SpO2 98 percent, respiratory rate 16, perfusion index 2.4."
    )
    payload = extract_eva_vitals_from_natural_language(text)
    assert payload is not None
    assert payload.heart_rate == 74
    assert payload.systolic_bp == 124
    assert payload.diastolic_bp == 82
    assert payload.ear_fullness_sinus_block is True
    assert payload.joint_musculoskeletal_pain is True
    assert payload.joint_location == "shoulder"
    assert payload.range_of_motion_percent == 85.0
    assert payload.spo2_percentage == 98.0
    assert payload.respiratory_rate_bpm == 16
    assert payload.perfusion_index == 2.4

    summary = format_verbal_eva_summary(payload, "Vance")
    assert "ear fullness detected" in summary
    assert "joint discomfort reported in shoulder" in summary
    assert "ROM 85%" in summary
    assert "SpO2 98%" in summary


def test_extract_eva_negative_symptoms():
    text = "Ears are clear and no joint pain."
    payload = extract_eva_vitals_from_natural_language(text)
    assert payload is not None
    assert payload.ear_fullness_sinus_block is False
    assert payload.joint_musculoskeletal_pain is False
    assert payload.heart_rate is None


# ---------------------------------------------------------------------------
# 2. Unit Tests for Fatigue Slot Extractor
# ---------------------------------------------------------------------------

def test_extract_fatigue_compound_vitals():
    text = "Slept for 7.5 hours, sleep quality 8 out of 10, subjective fatigue rating 3, reaction time 245 ms."
    payload = extract_fatigue_vitals_from_natural_language(text)
    assert payload is not None
    assert payload.sleep_hours_logged == 7.5
    assert payload.sleep_quality_rating == 8
    assert payload.subjective_fatigue == 3
    assert payload.reaction_time_ms == 245
    assert has_fatigue_vitals(payload) is True

    summary = format_verbal_fatigue_summary(payload, "Vance")
    assert "Sleep 7.5 hours" in summary
    assert "quality 8/10" in summary
    assert "fatigue 3/10" in summary
    assert "reaction latency 245 ms" in summary


def test_extract_fatigue_individual_metrics():
    text1 = "Reaction latency is 260 ms"
    payload1 = extract_fatigue_vitals_from_natural_language(text1)
    assert payload1 is not None
    assert payload1.reaction_time_ms == 260
    assert payload1.sleep_hours_logged is None

    text2 = "Quality rating 9 and fatigue level 2"
    payload2 = extract_fatigue_vitals_from_natural_language(text2)
    assert payload2 is not None
    assert payload2.sleep_quality_rating == 9
    assert payload2.subjective_fatigue == 2


# ---------------------------------------------------------------------------
# 3. Unit Tests for Intent Triggers
# ---------------------------------------------------------------------------

def test_intent_detection():
    # EVA checkup initiation
    assert is_eva_checkup_initiation("Start EVA checkup") is True
    assert is_eva_checkup_initiation("Begin pre-breathe checkup") is True
    assert is_eva_checkup_initiation("Start daily checkup") is False

    # Fatigue checkup initiation
    assert is_fatigue_checkup_initiation("Start fatigue checkup") is True
    assert is_fatigue_checkup_initiation("Begin alertness checkup") is True
    assert is_fatigue_checkup_initiation("Start EVA checkup") is False

    # EVA submission intent
    assert is_eva_submission_intent("Evaluate EVA clearance") is True
    assert is_eva_submission_intent("Submit EVA assessment") is True
    assert is_eva_submission_intent("Evaluate eva readiness") is True
    assert is_eva_submission_intent("Submit assessment") is False

    # Fatigue submission intent
    assert is_fatigue_submission_intent("Calculate fatigue index") is True
    assert is_fatigue_submission_intent("Submit fatigue assessment") is True
    assert is_fatigue_submission_intent("Calculate fatigue score") is True
    assert is_fatigue_submission_intent("Submit assessment") is False


# ---------------------------------------------------------------------------
# 4. Integration Tests: Conversational Checkup State Machines
# ---------------------------------------------------------------------------

@pytest.mark.asyncio
async def test_eva_checkup_dialogue_steps(client: AsyncClient, setup_eva_fatigue_context):
    mission_id, member_id = setup_eva_fatigue_context

    # Step 1 Initiation: "Start EVA checkup"
    res1 = await client.post(
        "/api/assistant/chat",
        json={
            "mission_id": mission_id,
            "crew_member_id": member_id,
            "message": "Start EVA checkup",
        },
    )
    assert res1.status_code == 200
    data1 = res1.json()
    assert data1["status_summary"] == "EVA_CHECKUP_STEP_1"
    assert "Step 1: Sleep Rest" in data1["reply"]
    assert any(
        a["action"] == ActionType.NAVIGATE.value and a["payload"].get("eva_checkup_step") == 1
        for a in data1["tool_actions"]
    )

    # Step 2: Provide Sleep Rest -> expect prompt for Step 2 (Cardiovascular & Dosimeter)
    res2 = await client.post(
        "/api/assistant/chat",
        json={
            "mission_id": mission_id,
            "crew_member_id": member_id,
            "message": "Slept 7.5 hours last night, cumulative sleep past 48 hours was 15 hours",
        },
    )
    assert res2.status_code == 200
    data2 = res2.json()
    assert data2["status_summary"] == "EVA_CHECKUP_STEP_2"
    assert "Step 2: Cardiovascular & Dosimeter" in data2["reply"]
    batch_act2 = next(a for a in data2["tool_actions"] if a["action"] == ActionType.BATCH_RECORD_EVA_VITALS.value)
    assert batch_act2["payload"]["sleep_last_24h"] == 7.5
    assert batch_act2["payload"]["sleep_last_48h"] == 15.0

    # Step 3: Provide Pulse, BP, Radiation -> expect prompt for Step 3 (Hyperbaric & Joint Screening)
    res3 = await client.post(
        "/api/assistant/chat",
        json={
            "mission_id": mission_id,
            "crew_member_id": member_id,
            "message": "Pre-EVA pulse 64, BP 118 over 76, dosimeter reading 0.12 mSv",
        },
    )
    assert res3.status_code == 200
    data3 = res3.json()
    assert data3["status_summary"] == "EVA_CHECKUP_STEP_3"
    assert "Step 3: Hyperbaric & Joint Screening" in data3["reply"]
    batch_act3 = next(a for a in data3["tool_actions"] if a["action"] == ActionType.BATCH_RECORD_EVA_VITALS.value)
    assert batch_act3["payload"]["heart_rate"] == 64
    assert batch_act3["payload"]["systolic_bp"] == 118
    assert batch_act3["payload"]["diastolic_bp"] == 76
    assert batch_act3["payload"]["recent_radiation_msv"] == 0.12

    # Step 4: Provide Screening -> expect READY_TO_SUBMIT_EVA
    res4 = await client.post(
        "/api/assistant/chat",
        json={
            "mission_id": mission_id,
            "crew_member_id": member_id,
            "message": "Ears are clear and no joint pain",
        },
    )
    assert res4.status_code == 200
    data4 = res4.json()
    assert data4["status_summary"] == "READY_TO_SUBMIT_EVA"
    assert "Pre-breathe screening protocol complete" in data4["reply"]
    assert "evaluate EVA clearance" in data4["reply"]
    batch_act4 = next(a for a in data4["tool_actions"] if a["action"] == ActionType.BATCH_RECORD_EVA_VITALS.value)
    assert batch_act4["payload"]["ear_fullness_sinus_block"] is False
    assert batch_act4["payload"]["joint_musculoskeletal_pain"] is False


@pytest.mark.asyncio
async def test_fatigue_checkup_dialogue_steps(client: AsyncClient, setup_eva_fatigue_context):
    mission_id, member_id = setup_eva_fatigue_context

    # Step 1 Initiation: "Start fatigue checkup"
    res1 = await client.post(
        "/api/assistant/chat",
        json={
            "mission_id": mission_id,
            "crew_member_id": member_id,
            "message": "Start fatigue checkup",
        },
    )
    assert res1.status_code == 200
    data1 = res1.json()
    assert data1["status_summary"] == "FATIGUE_CHECKUP_STEP_1"
    assert "Step 1: Sleep Duration & Restfulness" in data1["reply"]
    assert any(
        a["action"] == ActionType.NAVIGATE.value and a["payload"].get("fatigue_checkup_step") == 1
        for a in data1["tool_actions"]
    )

    # Step 2: Provide Sleep Duration & Quality -> expect prompt for Step 2 (Subjective Fatigue & Workload)
    res2 = await client.post(
        "/api/assistant/chat",
        json={
            "mission_id": mission_id,
            "crew_member_id": member_id,
            "message": "Slept for 7.0 hours, sleep quality rating was 8 out of 10",
        },
    )
    assert res2.status_code == 200
    data2 = res2.json()
    assert data2["status_summary"] == "FATIGUE_CHECKUP_STEP_2"
    assert "Step 2: Subjective Fatigue & Workload" in data2["reply"]
    batch_act2 = next(a for a in data2["tool_actions"] if a["action"] == ActionType.BATCH_RECORD_FATIGUE_VITALS.value)
    assert batch_act2["payload"]["sleep_hours_logged"] == 7.0
    assert batch_act2["payload"]["sleep_quality_rating"] == 8

    # Step 3: Provide Subjective Fatigue -> expect prompt for Step 3 (Psychomotor Reaction Latency)
    res3 = await client.post(
        "/api/assistant/chat",
        json={
            "mission_id": mission_id,
            "crew_member_id": member_id,
            "message": "Subjective fatigue level is 3",
        },
    )
    assert res3.status_code == 200
    data3 = res3.json()
    assert data3["status_summary"] == "FATIGUE_CHECKUP_STEP_3"
    assert "Step 3: Psychomotor Reaction Latency" in data3["reply"]
    batch_act3 = next(a for a in data3["tool_actions"] if a["action"] == ActionType.BATCH_RECORD_FATIGUE_VITALS.value)
    assert batch_act3["payload"]["subjective_fatigue"] == 3

    # Step 4: Provide Reaction Latency -> expect READY_TO_SUBMIT_FATIGUE
    res4 = await client.post(
        "/api/assistant/chat",
        json={
            "mission_id": mission_id,
            "crew_member_id": member_id,
            "message": "Reaction time is 245 ms",
        },
    )
    assert res4.status_code == 200
    data4 = res4.json()
    assert data4["status_summary"] == "READY_TO_SUBMIT_FATIGUE"
    assert "All fatigue telemetry parameters have been recorded" in data4["reply"]
    assert "calculate fatigue index" in data4["reply"]
    batch_act4 = next(a for a in data4["tool_actions"] if a["action"] == ActionType.BATCH_RECORD_FATIGUE_VITALS.value)
    assert batch_act4["payload"]["reaction_time_ms"] == 245


# ---------------------------------------------------------------------------
# 5. Integration Tests: Submission Intents & Direct Batch Recording
# ---------------------------------------------------------------------------

@pytest.mark.asyncio
async def test_submission_intents(client: AsyncClient, setup_eva_fatigue_context):
    mission_id, member_id = setup_eva_fatigue_context

    # EVA submission
    eva_res = await client.post(
        "/api/assistant/chat",
        json={
            "mission_id": mission_id,
            "crew_member_id": member_id,
            "message": "Evaluate EVA clearance",
        },
    )
    assert eva_res.status_code == 200
    eva_data = eva_res.json()
    assert eva_data["status_summary"] == "SUBMITTING_EVA"
    assert any(
        a["action"] == ActionType.SUBMIT_EVA_ASSESSMENT.value and a["target"] == "/assessments/eva"
        for a in eva_data["tool_actions"]
    )

    # Fatigue submission
    fatigue_res = await client.post(
        "/api/assistant/chat",
        json={
            "mission_id": mission_id,
            "crew_member_id": member_id,
            "message": "Calculate fatigue index",
        },
    )
    assert fatigue_res.status_code == 200
    fatigue_data = fatigue_res.json()
    assert fatigue_data["status_summary"] == "SUBMITTING_FATIGUE"
    assert any(
        a["action"] == ActionType.SUBMIT_FATIGUE_ASSESSMENT.value and a["target"] == "/assessments/fatigue"
        for a in fatigue_data["tool_actions"]
    )


@pytest.mark.asyncio
async def test_direct_compound_batch_recording(client: AsyncClient, setup_eva_fatigue_context):
    mission_id, member_id = setup_eva_fatigue_context

    # Direct EVA statement
    eva_direct = await client.post(
        "/api/assistant/chat",
        json={
            "mission_id": mission_id,
            "crew_member_id": member_id,
            "message": "Pre-EVA pulse 68, BP 120/80, slept 8 hours, dosimeter 0.15 mSv, ears clear, no joint pain",
        },
    )
    assert eva_direct.status_code == 200
    eva_payload = eva_direct.json()
    assert any(
        a["action"] == ActionType.BATCH_RECORD_EVA_VITALS.value and a["target"] == "/assessments/eva"
        for a in eva_payload["tool_actions"]
    )

    # Direct Fatigue statement
    fatigue_direct = await client.post(
        "/api/assistant/chat",
        json={
            "mission_id": mission_id,
            "crew_member_id": member_id,
            "message": "Slept 7 hours, sleep quality 8, fatigue rating 3, reaction time 230 ms",
        },
    )
    assert fatigue_direct.status_code == 200
    fatigue_payload = fatigue_direct.json()
    assert any(
        a["action"] == ActionType.BATCH_RECORD_FATIGUE_VITALS.value and a["target"] == "/assessments/fatigue"
        for a in fatigue_payload["tool_actions"]
    )
