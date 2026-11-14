from __future__ import annotations
import pytest
from httpx import AsyncClient
from uuid import uuid4
from app.schemas.assessment import (
    DailyHealthInput,
    EVACheckInput,
    ReadinessStatus,
    SecondaryJointVitals,
    SecondaryOcularVitals,
    SecondaryOrthostaticVitals,
    SecondaryRespiratoryVitals,
)
from app.scoring.daily_engine import evaluate_daily_health
from app.scoring.eva_engine import evaluate_eva_readiness


@pytest.fixture
async def setup_test_context(client: AsyncClient):
    m_res = await client.post(
        "/api/missions",
        json={
            "name": "Secondary Vitals Mission",
            "phase": "MARS_TRANSIT",
            "duration_days": 180,
            "comm_delay_sec": 300,
            "status": "ACTIVE",
        },
    )
    mission_id = m_res.json()["id"]

    c_res = await client.post(
        "/api/crews",
        json={
            "name": "Transit Crew Alpha",
            "callsign": "TRANSIT-1",
            "mission_type": "TRANSIT",
            "mission_id": mission_id,
        },
    )
    crew_id = c_res.json()["id"]

    mem_res = await client.post(
        "/api/crew-members",
        json={
            "name": "Dr. Sarah Lin",
            "callsign": "LIN",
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


def test_daily_scoring_ocular_iop_elevation():
    # Nominal baseline
    base_data = DailyHealthInput(
        crew_member_id=uuid4(),
        mission_id=uuid4(),
        systolic_bp=115,
        diastolic_bp=75,
        heart_rate=65,
        blood_glucose=90.0,
        body_temperature=36.7,
        sleep_hours=7.5,
        mood_score=8,
        symptoms=[],
    )
    score_nom, status_nom, lim_nom, tags_nom = evaluate_daily_health(base_data)
    assert score_nom == 100.0
    assert status_nom == ReadinessStatus.NOMINAL

    # Elevated IOP 23.4 mmHg (mild/moderate SANS risk: -15 pts)
    ocular_mild = SecondaryOcularVitals(
        iop_right_eye_mmhg=23.4,
        iop_left_eye_mmhg=21.5,
    )
    data_mild = base_data.model_copy(update={"ocular_vitals": ocular_mild})
    score_mild, status_mild, lim_mild, tags_mild = evaluate_daily_health(data_mild)
    assert score_mild == 85.0
    assert "SANS_NEURO_OCULAR" in tags_mild
    assert any("Elevated Intraocular Pressure" in f for f in lim_mild)

    # Severe Ocular Hypertension IOP 28.0 mmHg (-30 pts, forced CRITICAL)
    ocular_severe = SecondaryOcularVitals(
        iop_right_eye_mmhg=28.0,
        iop_left_eye_mmhg=22.0,
    )
    data_severe = base_data.model_copy(update={"ocular_vitals": ocular_severe})
    score_severe, status_severe, lim_severe, _ = evaluate_daily_health(data_severe)
    assert score_severe == 70.0
    assert status_severe == ReadinessStatus.CRITICAL
    assert any("Severe Ocular Hypertension" in f for f in lim_severe)


def test_daily_scoring_respiratory_hypoxia():
    base_data = DailyHealthInput(
        crew_member_id=uuid4(),
        mission_id=uuid4(),
        systolic_bp=115,
        diastolic_bp=75,
        heart_rate=65,
        blood_glucose=90.0,
        body_temperature=36.7,
        sleep_hours=7.5,
        mood_score=8,
        symptoms=[],
    )

    # SpO2 93% (-20 pts)
    resp_mild = SecondaryRespiratoryVitals(
        spo2_percentage=93.0,
        respiratory_rate_bpm=16,
    )
    data_mild = base_data.model_copy(update={"respiratory_vitals": resp_mild})
    score_mild, status_mild, lim_mild, tags_mild = evaluate_daily_health(data_mild)
    assert score_mild == 80.0
    assert "HOSTILE_CLOSED_ENVIRONMENT" in tags_mild
    assert any("Sub-optimal blood oxygen saturation" in f for f in lim_mild)

    # SpO2 90% (-40 pts and forced CRITICAL)
    resp_crit = SecondaryRespiratoryVitals(
        spo2_percentage=90.0,
        respiratory_rate_bpm=24,  # + tachypnea deduction -10
    )
    data_crit = base_data.model_copy(update={"respiratory_vitals": resp_crit})
    score_crit, status_crit, lim_crit, _ = evaluate_daily_health(data_crit)
    assert score_crit == 50.0
    assert status_crit == ReadinessStatus.CRITICAL
    assert any("Critical hypoxemia" in f for f in lim_crit)
    assert any("Tachypnea" in f for f in lim_crit)


def test_daily_scoring_orthostatic_deltas():
    base_data = DailyHealthInput(
        crew_member_id=uuid4(),
        mission_id=uuid4(),
        systolic_bp=115,
        diastolic_bp=75,
        heart_rate=65,
        blood_glucose=90.0,
        body_temperature=36.7,
        sleep_hours=7.5,
        mood_score=8,
        symptoms=[],
    )

    # Delta HR >= 30 bpm (POTS) and Delta SBP >= 20 mmHg (Orthostatic Hypotension)
    ortho = SecondaryOrthostaticVitals(
        supine_systolic_bp=125,
        supine_diastolic_bp=80,
        supine_heart_rate=62,
        standing_systolic_bp=100,  # Delta SBP = 25 mmHg
        standing_diastolic_bp=70,
        standing_heart_rate=98,    # Delta HR = 36 bpm
    )
    data = base_data.model_copy(update={"orthostatic_vitals": ortho})
    score, _, lim, tags = evaluate_daily_health(data)
    assert score == 50.0  # -25 for POTS, -25 for Orthostatic Hypotension
    assert "CARDIOVASCULAR" in tags
    assert any("Postural Orthostatic Tachycardia" in f for f in lim)
    assert any("Orthostatic Hypotension" in f for f in lim)


def test_eva_scoring_secondary_vitals():
    base_eva = EVACheckInput(
        crew_member_id=uuid4(),
        mission_id=uuid4(),
        systolic_bp=118,
        diastolic_bp=75,
        heart_rate=60,
        sleep_last_24h=8.0,
        sleep_last_48h=16.0,
        recent_radiation_msv=0.1,
        joint_musculoskeletal_pain=False,
        ear_fullness_sinus_block=False,
    )

    # Joint effusion / restricted ROM -> -30 pts, forced NOT_READY
    joint_bad = SecondaryJointVitals(
        joint_location="Right Knee",
        range_of_motion_percent=60.0,
        pocus_effusion_detected=True,
    )
    data_joint = base_eva.model_copy(update={"joint_vitals": joint_bad})
    score_j, status_j, lim_j, tags_j = evaluate_eva_readiness(data_joint)
    assert score_j == 70.0
    assert status_j == ReadinessStatus.NOT_READY
    assert any("Joint effusion" in f for f in lim_j)
    assert "ALTERED_GRAVITY" in tags_j

    # Respiratory sub-optimal SpO2 93% in EVA pre-breathe
    resp_eva = SecondaryRespiratoryVitals(
        spo2_percentage=93.0,
        respiratory_rate_bpm=14,
    )
    data_resp = base_eva.model_copy(update={"respiratory_vitals": resp_eva})
    score_r, status_r, lim_r, _ = evaluate_eva_readiness(data_resp)
    assert score_r == 75.0
    assert status_r == ReadinessStatus.CAUTION
    assert any("Sub-optimal pre-breathe SpO2" in f for f in lim_r)


@pytest.mark.asyncio
async def test_api_submit_secondary_vitals_persistence(
    client: AsyncClient, setup_test_context
):
    mission_id, member_id = setup_test_context

    # Submit Daily Health with Ocular and Respiratory vitals
    daily_payload = {
        "crew_member_id": member_id,
        "mission_id": mission_id,
        "systolic_bp": 118,
        "diastolic_bp": 76,
        "heart_rate": 64,
        "blood_glucose": 92.0,
        "body_temperature": 36.8,
        "sleep_hours": 7.5,
        "mood_score": 7,
        "symptoms": ["mild_eye_strain"],
        "anatomical_regions_flagged": ["head_eyes"],
        "ocular_vitals": {
            "iop_right_eye_mmhg": 23.5,
            "iop_left_eye_mmhg": 22.0,
            "near_acuity_logmar": 0.1,
            "amsler_grid_scotoma": False,
        },
        "respiratory_vitals": {
            "spo2_percentage": 94.0,
            "respiratory_rate_bpm": 18,
            "perfusion_index": 2.5,
        },
    }

    res = await client.post("/api/assessments/daily", json=daily_payload)
    assert res.status_code == 201, res.text
    data = res.json()
    assert data["score"] == 65.0  # -15 for IOP > 21, -20 for SpO2 < 95
    assert "SANS_NEURO_OCULAR" in data["hrp_risk_tags"]
    assert "HOSTILE_CLOSED_ENVIRONMENT" in data["hrp_risk_tags"]
    assert "ocular_vitals" in data["metrics"]
    assert data["metrics"]["ocular_vitals"]["iop_right_eye_mmhg"] == 23.5
    assert data["metrics"]["anatomical_regions_flagged"] == ["head_eyes"]

    # Submit EVA with Joint vitals
    eva_payload = {
        "crew_member_id": member_id,
        "mission_id": mission_id,
        "systolic_bp": 120,
        "diastolic_bp": 78,
        "heart_rate": 65,
        "sleep_last_24h": 7.5,
        "sleep_last_48h": 15.0,
        "recent_radiation_msv": 0.1,
        "joint_musculoskeletal_pain": False,
        "ear_fullness_sinus_block": False,
        "joint_vitals": {
            "joint_location": "Left Shoulder",
            "range_of_motion_percent": 55.0,
            "circumference_delta_cm": 1.2,
            "pocus_effusion_detected": True,
        },
    }
    res_eva = await client.post("/api/assessments/eva", json=eva_payload)
    assert res_eva.status_code == 201, res_eva.text
    data_eva = res_eva.json()
    assert data_eva["status"] == "NOT_READY"
    assert data_eva["metrics"]["joint_vitals"]["joint_location"] == "Left Shoulder"
