from __future__ import annotations
import uuid
import pytest
from httpx import AsyncClient
from app.schemas.assessment import EVACheckInput, FatigueCheckInput, ReadinessStatus
from app.scoring.eva_engine import evaluate_eva_readiness
from app.scoring.fatigue_engine import evaluate_fatigue_readiness, generate_fatigue_recommendations


@pytest.fixture
async def setup_scoring_context(client: AsyncClient):
    m_res = await client.post(
        "/api/missions",
        json={
            "name": "Artemis Scoring Mission",
            "phase": "LUNAR_SURFACE",
            "duration_days": 28,
            "comm_delay_sec": 3,
            "status": "ACTIVE",
        },
    )
    mission_id = m_res.json()["id"]

    c_res = await client.post(
        "/api/crews",
        json={
            "name": "Scoring Crew",
            "callsign": "SCORE",
            "mission_type": "EVA",
            "mission_id": mission_id,
        },
    )
    crew_id = c_res.json()["id"]

    mem_res = await client.post(
        "/api/crew-members",
        json={
            "name": "Lt. Daniel Brooks",
            "callsign": "ORION",
            "role": "MISSION_SPECIALIST",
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


def test_actigraphy_fatigue_scoring():
    dummy_member_id = uuid.uuid4()
    dummy_mission_id = uuid.uuid4()

    input_data = FatigueCheckInput(
        crew_member_id=dummy_member_id,
        mission_id=dummy_mission_id,
        sleep_hours_logged=8.0,
        sleep_quality_rating=8,
        subjective_fatigue=2,
        reaction_time_ms=250,
    )
    baselines = {"target_sleep_hours": 8.0}

    # 1. Nominal actigraphy
    nominal_actigraphy = {
        "total_sleep_hours": 8.0,
        "total_micro_arousals": 0,
        "efficiency_percentage": 100.0,
    }
    score, status, limiting, tags = evaluate_fatigue_readiness(
        input_data, baselines=baselines, actigraphy_summary=nominal_actigraphy
    )
    assert score == 100.0
    assert status == ReadinessStatus.READY

    # 2. Actigraphy with sleep debt, 4 micro-arousals (4 * 2.5 = 10 pts deduction), and 80% efficiency (20 * 0.25 = 5 pts deduction)
    impaired_actigraphy = {
        "total_sleep_hours": 6.5,  # 1.5h sleep debt -> 1.5 * 12 = 18 pts deduction
        "total_micro_arousals": 4,  # 10 pts deduction
        "efficiency_percentage": 80.0,  # 5 pts deduction
    }
    # Total deduction = 18 + 10 + 5 = 33 pts -> score = 67.0 (CAUTION)
    score_imp, status_imp, limiting_imp, tags_imp = evaluate_fatigue_readiness(
        input_data, baselines=baselines, actigraphy_summary=impaired_actigraphy
    )
    assert score_imp == 67.0
    assert status_imp == ReadinessStatus.CAUTION
    assert any("Sleep fragmentation" in f for f in limiting_imp)
    assert any("sleep efficiency" in f for f in limiting_imp)
    assert "COGNITIVE_PERFORMANCE" in tags_imp


def test_fatigue_recommendations_generation():
    dummy_member_id = uuid.uuid4()
    dummy_mission_id = uuid.uuid4()
    # Impaired astronaut with 4.5h sleep (3.5h sleep debt), reaction time 550ms, fatigue 8
    fatigued_input = FatigueCheckInput(
        crew_member_id=dummy_member_id,
        mission_id=dummy_mission_id,
        sleep_hours_logged=4.5,
        sleep_quality_rating=3,
        subjective_fatigue=8,
        reaction_time_ms=550,
    )
    baselines = {"target_sleep_hours": 8.0}
    score, status, limiting, tags = evaluate_fatigue_readiness(fatigued_input, baselines=baselines)
    assert status == ReadinessStatus.NOT_READY

    recs = generate_fatigue_recommendations(status, limiting, fatigued_input, baselines=baselines)
    assert len(recs) >= 3
    # Verify sleep recovery, operational throttling, and light therapy recommendations are present
    assert any("sleep extension" in r.lower() or "nap" in r.lower() for r in recs)
    assert any("stand down" in r.lower() or "restriction" in r.lower() for r in recs)
    assert any("light therapy" in r.lower() for r in recs)
    assert any("caffeine" in r.lower() for r in recs)


def test_pre_eva_lockout():
    dummy_member_id = uuid.uuid4()
    dummy_mission_id = uuid.uuid4()

    # Sleep < 5.0h locks EVA to NOT_READY with -40 penalty
    eva_input = EVACheckInput(
        crew_member_id=dummy_member_id,
        mission_id=dummy_mission_id,
        systolic_bp=120,
        diastolic_bp=80,
        heart_rate=65,
        sleep_last_24h=4.2,
        sleep_last_48h=10.0,
        recent_radiation_msv=0.1,
    )
    score, status, limiting, tags = evaluate_eva_readiness(eva_input)
    assert score == 60.0
    assert status == ReadinessStatus.NOT_READY
    assert any("Critical sleep deprivation" in f for f in limiting)
    assert "COGNITIVE_PERFORMANCE" in tags

    # Also test via actigraphy_summary override
    eva_input_nominal = EVACheckInput(
        crew_member_id=dummy_member_id,
        mission_id=dummy_mission_id,
        systolic_bp=120,
        diastolic_bp=80,
        heart_rate=65,
        sleep_last_24h=8.0,
        sleep_last_48h=16.0,
        recent_radiation_msv=0.1,
    )
    actigraphy_critical = {"total_sleep_hours": 4.5, "total_micro_arousals": 2}
    score_act, status_act, limiting_act, tags_act = evaluate_eva_readiness(
        eva_input_nominal, actigraphy_summary=actigraphy_critical
    )
    assert score_act == 60.0
    assert status_act == ReadinessStatus.NOT_READY
    assert any("Critical sleep deprivation" in f for f in limiting_act)


def test_pre_eva_micro_arousals():
    dummy_member_id = uuid.uuid4()
    dummy_mission_id = uuid.uuid4()

    eva_input = EVACheckInput(
        crew_member_id=dummy_member_id,
        mission_id=dummy_mission_id,
        systolic_bp=120,
        diastolic_bp=80,
        heart_rate=65,
        sleep_last_24h=7.5,
        sleep_last_48h=15.0,
        recent_radiation_msv=0.1,
    )
    actigraphy_fragmented = {"total_sleep_hours": 7.5, "total_micro_arousals": 10}
    score, status, limiting, _ = evaluate_eva_readiness(
        eva_input, actigraphy_summary=actigraphy_fragmented
    )
    # -15 pts penalty for >8 micro-arousals -> 85.0
    assert score == 85.0
    assert any("High sleep fragmentation" in f for f in limiting)


@pytest.mark.asyncio
async def test_critical_voice_notification_created(client: AsyncClient, setup_scoring_context):
    mission_id, member_id = setup_scoring_context

    # Simulate acute sleep debt stream
    sim_res = await client.post(
        "/api/telemetry/simulate-stream",
        json={
            "crew_member_id": member_id,
            "mission_id": mission_id,
            "duration_hours": 24.0,
            "scenario_profile": "ACUTE_SLEEP_DEBT",
        },
    )
    assert sim_res.status_code == 201

    # Check notification with channel="VOICE"
    notifs_res = await client.get(f"/api/notifications?crew_member_id={member_id}")
    assert notifs_res.status_code == 200
    notifs = notifs_res.json()
    voice_notifs = [n for n in notifs if n.get("channel") == "VOICE"]
    assert len(voice_notifs) >= 1
    assert "Critical Sleep Deficit" in voice_notifs[0]["title"]


@pytest.mark.asyncio
async def test_dialogue_engine_wearable_intent(client: AsyncClient, setup_scoring_context):
    mission_id, member_id = setup_scoring_context

    # Seed sleep epoch
    await client.post(
        "/api/telemetry/simulate-stream",
        json={
            "crew_member_id": member_id,
            "mission_id": mission_id,
            "duration_hours": 24.0,
            "scenario_profile": "NOMINAL_CIRCADIAN",
        },
    )

    # Ask dialogue assistant about wearable metrics
    chat_res = await client.post(
        "/api/assistant/chat",
        json={
            "crew_member_id": member_id,
            "mission_id": mission_id,
            "message": "Assistant, read my latest wearable sleep metrics",
        },
    )
    assert chat_res.status_code == 200
    reply = chat_res.json()["reply"]
    assert "wearable sleep summary indicates" in reply
    assert "efficiency" in reply
    assert "micro-arousal" in reply


@pytest.mark.asyncio
async def test_dialogue_engine_why_eva_locked_intent(client: AsyncClient, setup_scoring_context):
    mission_id, member_id = setup_scoring_context

    # Seed acute sleep debt
    await client.post(
        "/api/telemetry/simulate-stream",
        json={
            "crew_member_id": member_id,
            "mission_id": mission_id,
            "duration_hours": 24.0,
            "scenario_profile": "ACUTE_SLEEP_DEBT",
        },
    )

    # Ask assistant why EVA is restricted/locked
    chat_res = await client.post(
        "/api/assistant/chat",
        json={
            "crew_member_id": member_id,
            "mission_id": mission_id,
            "message": "Why is my EVA locked?",
        },
    )
    assert chat_res.status_code == 200
    reply = chat_res.json()["reply"]
    assert "restricted due to objective wearable actigraphy" in reply or "restricted" in reply.lower()
