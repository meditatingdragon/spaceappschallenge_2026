from __future__ import annotations
from uuid import UUID
import pytest
from httpx import AsyncClient
from sqlalchemy.ext.asyncio import AsyncSession
from app.models.alert import Notification


@pytest.mark.asyncio
async def test_tasks_crud_and_reorder(client: AsyncClient):
    # 1. Create a mission with profile
    mission_res = await client.post(
        "/api/missions",
        json={
            "name": "Artemis XI Task Operations",
            "phase": "LUNAR_SURFACE",
            "duration_hours": 240,
            "tasks": [
                {
                    "task_id": "TSK-01",
                    "title": "Initial Habitat Setup",
                    "priority": "HIGH",
                    "estimated_duration_hours": 4.0,
                    "assigned_roles": ["COMMANDER"],
                    "phase": "LUNAR_SURFACE",
                    "order_index": 0,
                },
                {
                    "task_id": "TSK-02",
                    "title": "Comm Array Alignment",
                    "priority": "MEDIUM",
                    "estimated_duration_hours": 2.5,
                    "assigned_roles": ["FLIGHT_ENGINEER"],
                    "phase": "LUNAR_SURFACE",
                    "order_index": 1,
                },
            ],
        },
    )
    assert mission_res.status_code == 201
    mission_id = mission_res.json()["id"]

    # 2. GET tasks
    tasks_res = await client.get(f"/api/missions/{mission_id}/tasks")
    assert tasks_res.status_code == 200
    tasks = tasks_res.json()
    assert len(tasks) == 2
    assert tasks[0]["task_id"] == "TSK-01"
    assert tasks[1]["task_id"] == "TSK-02"

    # 3. PUT tasks (reorder / replace)
    reordered_tasks = [
        {
            "task_id": "TSK-02",
            "title": "Comm Array Alignment (Prioritized)",
            "priority": "CRITICAL",
            "estimated_duration_hours": 3.0,
            "assigned_roles": ["COMMANDER", "FLIGHT_ENGINEER"],
            "phase": "LUNAR_SURFACE",
            "order_index": 0,
        },
        {
            "task_id": "TSK-01",
            "title": "Initial Habitat Setup",
            "priority": "MEDIUM",
            "estimated_duration_hours": 4.0,
            "assigned_roles": ["MISSION_SPECIALIST"],
            "phase": "LUNAR_SURFACE",
            "order_index": 1,
        },
        {
            "task_id": "TSK-03",
            "title": "Geological Survey",
            "priority": "LOW",
            "estimated_duration_hours": 5.0,
            "assigned_roles": ["PAYLOAD_SPECIALIST"],
            "phase": "LUNAR_SURFACE",
            "order_index": 2,
        },
    ]
    put_res = await client.put(f"/api/missions/{mission_id}/tasks", json={"tasks": reordered_tasks})
    assert put_res.status_code == 200
    updated_tasks = put_res.json()
    assert len(updated_tasks) == 3
    assert updated_tasks[0]["task_id"] == "TSK-02"
    assert updated_tasks[0]["priority"] == "CRITICAL"
    assert updated_tasks[2]["task_id"] == "TSK-03"


@pytest.mark.asyncio
async def test_schedule_events_and_filtering(client: AsyncClient):
    # 1. Create a mission with profile
    mission_res = await client.post(
        "/api/missions",
        json={
            "name": "Artemis XII Timeline",
            "phase": "LUNAR_SURFACE",
            "duration_hours": 500,
            "schedule_events": [
                {
                    "event_id": "EVT-EVA-01",
                    "title": "Geology EVA",
                    "event_type": "EVA",
                    "severity_risk_level": "HAZARDOUS",
                    "scheduled_met_hours": 48.0,
                    "estimated_duration_hours": 6.0,
                    "requires_pre_objective_screening": True,
                    "pre_screening_lead_time_hours": 24.0,
                },
                {
                    "event_id": "EVT-DOCK-01",
                    "title": "Lander Resupply Docking",
                    "event_type": "DOCKING",
                    "severity_risk_level": "ELEVATED",
                    "scheduled_met_hours": 96.0,
                    "estimated_duration_hours": 2.0,
                    "requires_pre_objective_screening": False,
                    "pre_screening_lead_time_hours": 12.0,
                },
            ],
        },
    )
    assert mission_res.status_code == 201
    mission_id = mission_res.json()["id"]

    # 2. Add an event via POST
    new_event = {
        "event_id": "EVT-RES-01",
        "title": "Soil Sample Analysis",
        "event_type": "RESEARCH_EXPERIMENT",
        "severity_risk_level": "ROUTINE",
        "scheduled_met_hours": 60.0,
        "estimated_duration_hours": 4.0,
        "requires_pre_objective_screening": True,
        "pre_screening_lead_time_hours": 6.0,
    }
    post_res = await client.post(f"/api/missions/{mission_id}/schedule-events", json=new_event)
    assert post_res.status_code == 201
    assert post_res.json()["event_id"] == "EVT-RES-01"

    # 3. GET events without filters
    events_all = await client.get(f"/api/missions/{mission_id}/schedule-events")
    assert events_all.status_code == 200
    assert len(events_all.json()) == 3

    # 4. GET events filtered by event_type=EVA
    events_eva = await client.get(f"/api/missions/{mission_id}/schedule-events?event_type=EVA")
    assert events_eva.status_code == 200
    assert len(events_eva.json()) == 1
    assert events_eva.json()[0]["event_id"] == "EVT-EVA-01"

    # 5. GET events filtered by screening_required=true
    events_screen = await client.get(
        f"/api/missions/{mission_id}/schedule-events?screening_required=true"
    )
    assert events_screen.status_code == 200
    assert len(events_screen.json()) == 2


@pytest.mark.asyncio
async def test_screening_trigger_and_notification_flow(client: AsyncClient, db_session: AsyncSession):
    # 1. Create a mission with profile and an EVA event requiring screening
    mission_res = await client.post(
        "/api/missions",
        json={
            "name": "Artemis Screening Mission",
            "phase": "LUNAR_SURFACE",
            "duration_hours": 720,
            "schedule_events": [
                {
                    "event_id": "EVT-EVA-MANDATORY",
                    "title": "South Pole Crater Traverse",
                    "event_type": "EVA",
                    "severity_risk_level": "HAZARDOUS",
                    "scheduled_met_hours": 48.0,
                    "estimated_duration_hours": 6.5,
                    "requires_pre_objective_screening": True,
                    "pre_screening_lead_time_hours": 24.0,
                }
            ],
        },
    )
    assert mission_res.status_code == 201
    mission_id = mission_res.json()["id"]

    # 2. Create Crew and assign to Mission
    crew_res = await client.post(
        "/api/crews",
        json={
            "name": "Polar Expedition Unit",
            "callsign": "POLAR",
            "mission_type": "SURFACE",
            "mission_id": mission_id,
        },
    )
    assert crew_res.status_code == 201
    crew_id = crew_res.json()["id"]

    # 3. Create Crew Member
    member_res = await client.post(
        "/api/crew-members",
        json={
            "name": "CDR John Young",
            "callsign": "POLAR-1",
            "role": "COMMANDER",
            "crew_id": crew_id,
            "baselines": {
                "resting_heart_rate": 60,
                "blood_pressure_systolic": 115,
                "blood_pressure_diastolic": 75,
                "target_sleep_hours": 8.0,
            },
        },
    )
    assert member_res.status_code == 201
    member_id = member_res.json()["id"]

    # 4. Evaluate screening at MET = 10.0 (Lead window is 48 - 24 = 24.0 .. 48.0). MET 10.0 is before window!
    eval_res1 = await client.post(
        f"/api/missions/{mission_id}/schedule-events/evaluate-screenings",
        json={"current_met_hours": 10.0},
    )
    assert eval_res1.status_code == 200
    assert eval_res1.json()["triggered_notifications"] == 0

    # 5. Evaluate screening at MET = 30.0 (Inside window: 24 <= 30 < 48; 18h remaining -> WARNING, channel UI)
    eval_res2 = await client.post(
        f"/api/missions/{mission_id}/schedule-events/evaluate-screenings",
        json={"current_met_hours": 30.0},
    )
    assert eval_res2.status_code == 200
    res2_data = eval_res2.json()
    assert res2_data["triggered_notifications"] == 1
    assert len(res2_data["notifications_created"]) == 1
    notif_id = res2_data["notifications_created"][0]

    # Verify notification in DB
    notif = await db_session.get(Notification, UUID(notif_id))
    assert notif is not None
    assert notif.mission_id == UUID(mission_id)
    assert notif.crew_member_id == UUID(member_id)
    assert "Pre-Objective Screening: South Pole Crater Traverse" in notif.title
    assert "18.0h remaining" in notif.body
    assert notif.channel == "UI"

    # 6. Evaluate screening again at MET = 35.0 (Duplicate avoidance check)
    eval_res3 = await client.post(
        f"/api/missions/{mission_id}/schedule-events/evaluate-screenings",
        json={"current_met_hours": 35.0},
    )
    assert eval_res3.status_code == 200
    assert eval_res3.json()["triggered_notifications"] == 0

    # 7. Now submit an EVA assessment for member
    assessment_payload = {
        "crew_member_id": member_id,
        "mission_id": mission_id,
        "systolic_bp": 118,
        "diastolic_bp": 78,
        "heart_rate": 65,
        "sleep_last_24h": 8.0,
        "sleep_last_48h": 16.0,
        "recent_radiation_msv": 0.05,
        "joint_musculoskeletal_pain": False,
        "ear_fullness_sinus_block": False,
    }
    ass_res = await client.post("/api/assessments/eva", json=assessment_payload)
    assert ass_res.status_code == 201

    # 8. Create another member in same crew without assessment
    member2_res = await client.post(
        "/api/crew-members",
        json={
            "name": "Dr. Mae Jemison",
            "callsign": "POLAR-2",
            "role": "MISSION_SPECIALIST",
            "crew_id": crew_id,
            "baselines": {
                "resting_heart_rate": 62,
                "blood_pressure_systolic": 118,
                "blood_pressure_diastolic": 76,
                "target_sleep_hours": 8.0,
            },
        },
    )
    assert member2_res.status_code == 201
    member2_id = member2_res.json()["id"]

    # 9. Evaluate screening at MET = 46.5 (1.5h remaining -> CRITICAL, channel VOICE)
    # Member 1 has completed assessment -> no alert
    # Member 2 has NOT completed assessment -> CRITICAL alert triggered with channel VOICE
    eval_res4 = await client.post(
        f"/api/missions/{mission_id}/schedule-events/evaluate-screenings",
        json={"current_met_hours": 46.5},
    )
    assert eval_res4.status_code == 200
    res4_data = eval_res4.json()
    assert res4_data["triggered_notifications"] == 1

    notif2_id = res4_data["notifications_created"][0]
    notif2 = await db_session.get(Notification, UUID(notif2_id))
    assert notif2 is not None
    assert notif2.crew_member_id == UUID(member2_id)
    assert notif2.channel == "VOICE"
    assert "1.5h remaining" in notif2.body
