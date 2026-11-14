from __future__ import annotations
import pytest
from httpx import AsyncClient


@pytest.fixture
async def setup_member(client: AsyncClient):
    m_res = await client.post(
        "/api/missions",
        json={
            "name": "Alert Test Mission",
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
            "name": "Transit Crew",
            "callsign": "TRANSIT",
            "mission_type": "DEEP_SPACE",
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
async def test_alert_generation_and_notification_flow(
    client: AsyncClient, setup_member
):
    mission_id, member_id = setup_member

    # 1. Submit critical daily assessment (fever + acute sleep loss < 4.5h)
    daily_payload = {
        "crew_member_id": member_id,
        "mission_id": mission_id,
        "systolic_bp": 125,
        "diastolic_bp": 82,
        "heart_rate": 65,
        "blood_glucose": 90.0,
        "body_temperature": 38.6,  # triggers fever alert
        "sleep_hours": 3.5,        # triggers critical sleep alert
        "mood_score": 4,
        "symptoms": ["headache"],
    }
    res = await client.post("/api/assessments/daily", json=daily_payload)
    assert res.status_code == 201

    # 2. Query alerts
    res = await client.get(f"/api/alerts?crew_member_id={member_id}&acknowledged=false")
    assert res.status_code == 200
    alerts = res.json()
    assert len(alerts) >= 2  # fever and fatigue
    categories = [a["category"] for a in alerts]
    assert "HOSTILE_ENVIRONMENT" in categories
    assert "FATIGUE" in categories

    alert_id = alerts[0]["id"]
    assert alerts[0]["acknowledged"] is False

    # 3. Acknowledge an alert
    res = await client.patch(f"/api/alerts/{alert_id}/acknowledge")
    assert res.status_code == 200
    assert res.json()["acknowledged"] is True

    # 4. Check notifications
    res = await client.get(f"/api/notifications?crew_member_id={member_id}")
    assert res.status_code == 200
    notifs = res.json()
    assert len(notifs) >= 2
    assert any(n["channel"] == "VOICE" for n in notifs)

    # 5. Check unread count
    res = await client.get(f"/api/notifications/unread-count?crew_member_id={member_id}")
    assert res.status_code == 200
    unread = res.json()["unread_count"]
    assert unread >= 2

    # 6. Mark one notification as read
    notif_id = notifs[0]["id"]
    res = await client.patch(f"/api/notifications/{notif_id}/read")
    assert res.status_code == 200
    assert res.json()["is_read"] is True

    # Verify unread count decremented
    res = await client.get(f"/api/notifications/unread-count?crew_member_id={member_id}")
    assert res.json()["unread_count"] == unread - 1

    # 7. Mark all read
    res = await client.post(
        "/api/notifications/mark-all-read",
        json={"crew_member_id": member_id},
    )
    assert res.status_code == 200
    assert res.json()["updated_count"] >= 1

    # Check unread count is now 0
    res = await client.get(f"/api/notifications/unread-count?crew_member_id={member_id}")
    assert res.json()["unread_count"] == 0

