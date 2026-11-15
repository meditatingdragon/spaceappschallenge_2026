from __future__ import annotations
from datetime import datetime, timezone
import uuid
import pytest
from httpx import AsyncClient


@pytest.fixture
async def setup_test_context(client: AsyncClient):
    m_res = await client.post(
        "/api/missions",
        json={
            "name": "Artemis Telemetry Mission",
            "phase": "LUNAR_SURFACE",
            "duration_days": 14,
            "comm_delay_sec": 2,
            "status": "ACTIVE",
        },
    )
    mission_id = m_res.json()["id"]

    c_res = await client.post(
        "/api/crews",
        json={
            "name": "Surface Alpha",
            "callsign": "ALPHA",
            "mission_type": "EVA",
            "mission_id": mission_id,
        },
    )
    crew_id = c_res.json()["id"]

    mem_res = await client.post(
        "/api/crew-members",
        json={
            "name": "Dr. Sarah Lin",
            "callsign": "VALKYRIE",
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
async def test_batch_ingest_actigraphy(client: AsyncClient, setup_test_context):
    mission_id, member_id = setup_test_context
    now = datetime.now(timezone.utc).isoformat()

    packets = [
        {
            "timestamp_met": 10.0 + (i * 0.25),
            "recorded_at": now,
            "sampling_interval_min": 15,
            "activity_count": 200 + (i * 10),
            "estimated_state": "AWAKE" if i < 16 else "NREM_SLEEP",
            "heart_rate_bpm": 70,
            "heart_rate_variability_ms": 65.0,
            "skin_temperature_celsius": 36.6,
            "micro_arousal_detected": False,
            "sync_status": "ONLINE" if i % 2 == 0 else "CACHED_SYNC",
        }
        for i in range(20)
    ]
    # Add one CACHED_OFFLINE packet to test enum parity
    packets.append({
        "timestamp_met": 15.0,
        "recorded_at": now,
        "sampling_interval_min": 15,
        "activity_count": 10,
        "estimated_state": "REM_SLEEP",
        "heart_rate_bpm": 58,
        "heart_rate_variability_ms": 72.0,
        "skin_temperature_celsius": 36.3,
        "micro_arousal_detected": True,
        "sync_status": "CACHED_OFFLINE",
    })

    res = await client.post(
        "/api/telemetry/actigraphy",
        json={
            "crew_member_id": member_id,
            "mission_id": mission_id,
            "packets": packets,
        },
    )
    assert res.status_code == 201
    data = res.json()
    assert data["ingested_count"] == 21
    assert "sleep_epochs_generated" in data


@pytest.mark.asyncio
async def test_idempotent_ingestion(client: AsyncClient, setup_test_context):
    mission_id, member_id = setup_test_context
    now = datetime.now(timezone.utc).isoformat()

    packets = [
        {
            "timestamp_met": 20.0 + (i * 0.25),
            "recorded_at": now,
            "sampling_interval_min": 15,
            "activity_count": 50,
            "estimated_state": "AWAKE",
            "heart_rate_bpm": 68,
            "sync_status": "ONLINE",
        }
        for i in range(4)
    ]

    # Ingest batch
    res1 = await client.post(
        "/api/telemetry/actigraphy",
        json={
            "crew_member_id": member_id,
            "mission_id": mission_id,
            "packets": packets,
        },
    )
    assert res1.status_code == 201
    assert res1.json()["ingested_count"] == 4

    # Re-ingest duplicate batch
    res2 = await client.post(
        "/api/telemetry/actigraphy",
        json={
            "crew_member_id": member_id,
            "mission_id": mission_id,
            "packets": packets,
        },
    )
    assert res2.status_code == 201
    # Should skip duplicates
    assert res2.json()["ingested_count"] == 0


@pytest.mark.asyncio
async def test_query_actigraphy_with_filters(client: AsyncClient, setup_test_context):
    mission_id, member_id = setup_test_context
    now = datetime.now(timezone.utc).isoformat()

    packets = [
        {
            "timestamp_met": float(i),
            "recorded_at": now,
            "sampling_interval_min": 15,
            "activity_count": 100,
            "estimated_state": "AWAKE",
            "sync_status": "ONLINE",
        }
        for i in range(10)
    ]
    await client.post(
        "/api/telemetry/actigraphy",
        json={
            "crew_member_id": member_id,
            "mission_id": mission_id,
            "packets": packets,
        },
    )

    # Filter start_met=3.0, end_met=7.0
    res = await client.get(f"/api/telemetry/actigraphy/{member_id}?start_met=3.0&end_met=7.0&limit=10")
    assert res.status_code == 200
    items = res.json()
    assert len(items) == 5
    for item in items:
        assert 3.0 <= item["timestamp_met"] <= 7.0


@pytest.mark.asyncio
async def test_get_sleep_summaries_endpoint(client: AsyncClient, setup_test_context):
    mission_id, member_id = setup_test_context

    # Simulate stream to generate sleep epochs
    sim_res = await client.post(
        "/api/telemetry/simulate-stream",
        json={
            "crew_member_id": member_id,
            "mission_id": mission_id,
            "duration_hours": 24.0,
            "scenario_profile": "NOMINAL_CIRCADIAN",
        },
    )
    assert sim_res.status_code == 201
    assert sim_res.json()["packets_generated"] == 96

    # Query sleep summaries
    summary_res = await client.get(f"/api/telemetry/sleep-summary/{member_id}")
    assert summary_res.status_code == 200
    summaries = summary_res.json()
    assert len(summaries) >= 1
    assert summaries[0]["total_sleep_hours"] > 0.0


@pytest.mark.asyncio
async def test_simulate_stream_endpoint(client: AsyncClient, setup_test_context):
    mission_id, member_id = setup_test_context

    # Simulate acute sleep debt
    res = await client.post(
        "/api/telemetry/simulate-stream",
        json={
            "crew_member_id": member_id,
            "mission_id": mission_id,
            "duration_hours": 24.0,
            "scenario_profile": "ACUTE_SLEEP_DEBT",
        },
    )
    assert res.status_code == 201
    data = res.json()
    assert data["scenario_profile"] == "ACUTE_SLEEP_DEBT"
    assert data["packets_generated"] == 96
    assert data["alerts_triggered"] >= 1


@pytest.mark.asyncio
async def test_not_found_errors(client: AsyncClient, setup_test_context):
    mission_id, _ = setup_test_context
    random_id = str(uuid.uuid4())

    # Get non-existent member actigraphy
    res1 = await client.get(f"/api/telemetry/actigraphy/{random_id}")
    assert res1.status_code == 404

    # Get non-existent member sleep summary
    res2 = await client.get(f"/api/telemetry/sleep-summary/{random_id}")
    assert res2.status_code == 404

    # Ingest for non-existent member
    res3 = await client.post(
        "/api/telemetry/actigraphy",
        json={
            "crew_member_id": random_id,
            "mission_id": mission_id,
            "packets": [{
                "timestamp_met": 1.0,
                "recorded_at": datetime.now(timezone.utc).isoformat(),
                "sampling_interval_min": 15,
                "activity_count": 100,
                "estimated_state": "AWAKE",
            }],
        },
    )
    assert res3.status_code == 404
