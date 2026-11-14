from __future__ import annotations
import pytest
from httpx import AsyncClient


@pytest.mark.asyncio
async def test_roster_hierarchy_and_assignment(client: AsyncClient):
    # 1. Create a Mission
    mission_payload = {
        "name": "Artemis III Surface Expedition",
        "phase": "LUNAR_SURFACE",
        "duration_days": 30,
        "comm_delay_sec": 3,
        "status": "ACTIVE",
    }
    res = await client.post("/api/missions", json=mission_payload)
    assert res.status_code == 201, res.text
    mission = res.json()
    mission_id = mission["id"]
    assert mission["name"] == mission_payload["name"]

    # 2. Create a Crew without mission
    crew_payload = {
        "name": "Vanguard Lunar Team",
        "callsign": "VANGUARD",
        "mission_type": "SURFACE_EXPLORATION",
    }
    res = await client.post("/api/crews", json=crew_payload)
    assert res.status_code == 201, res.text
    crew = res.json()
    crew_id = crew["id"]
    assert crew["mission_id"] is None

    # 3. Assign Crew to Mission via PUT /api/crews/{id}/mission/{id}
    res = await client.put(f"/api/crews/{crew_id}/mission/{mission_id}")
    assert res.status_code == 200, res.text
    updated_crew = res.json()
    assert updated_crew["mission_id"] == mission_id

    # 4. Create Crew Members
    member1_payload = {
        "name": "Dr. Sarah Chen",
        "callsign": "NOVA-1",
        "role": "COMMANDER",
        "crew_id": crew_id,
        "baselines": {
            "resting_heart_rate": 62,
            "blood_pressure_systolic": 118,
            "blood_pressure_diastolic": 76,
            "target_sleep_hours": 8.0,
        },
    }
    res = await client.post("/api/crew-members", json=member1_payload)
    assert res.status_code == 201, res.text
    member1 = res.json()
    member1_id = member1["id"]
    assert member1["crew_id"] == crew_id

    member2_payload = {
        "name": "Alex Vance",
        "callsign": "ORBIT-2",
        "role": "FLIGHT_ENGINEER",
        "baselines": {
            "resting_heart_rate": 68,
            "blood_pressure_systolic": 122,
            "blood_pressure_diastolic": 80,
            "target_sleep_hours": 7.5,
        },
    }
    res = await client.post("/api/crew-members", json=member2_payload)
    assert res.status_code == 201, res.text
    member2 = res.json()
    member2_id = member2["id"]
    assert member2["crew_id"] is None

    # Assign member2 to crew
    res = await client.put(f"/api/crew-members/{member2_id}/crew/{crew_id}")
    assert res.status_code == 200, res.text
    assert res.json()["crew_id"] == crew_id

    # 5. Verify hierarchy through Mission GET
    res = await client.get(f"/api/missions/{mission_id}")
    assert res.status_code == 200, res.text
    mission_detail = res.json()
    assert len(mission_detail["crews"]) == 1
    assert mission_detail["crews"][0]["id"] == crew_id
    assert len(mission_detail["crews"][0]["members"]) == 2

    # 6. Verify Crew GET
    res = await client.get(f"/api/crews/{crew_id}")
    assert res.status_code == 200
    crew_detail = res.json()
    assert len(crew_detail["members"]) == 2

    # 7. Verify Telemetry snapshot endpoint
    res = await client.get(f"/api/missions/{mission_id}/roster-telemetry")
    assert res.status_code == 200, res.text
    telemetry = res.json()
    assert len(telemetry) == 2
    names = [t["name"] for t in telemetry]
    assert "Dr. Sarah Chen" in names
    assert "Alex Vance" in names

    # 8. Filter checks
    res = await client.get(f"/api/crews?mission_id={mission_id}")
    assert len(res.json()) == 1

    res = await client.get(f"/api/crew-members?crew_id={crew_id}")
    assert len(res.json()) == 2

    # 9. Error cases
    fake_id = "00000000-0000-0000-0000-000000000000"
    res = await client.get(f"/api/missions/{fake_id}")
    assert res.status_code == 404

    res = await client.put(f"/api/crews/{crew_id}/mission/{fake_id}")
    assert res.status_code == 404

    res = await client.put(f"/api/crew-members/{member1_id}/crew/{fake_id}")
    assert res.status_code == 404

