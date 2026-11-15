from __future__ import annotations
from datetime import datetime, timezone
import pytest
from sqlalchemy import select, text
from sqlalchemy.ext.asyncio import AsyncSession
from app.models.roster import Crew, CrewMember, Mission
from app.models.telemetry import ActigraphyTelemetry, SleepEpochSummary


@pytest.mark.asyncio
async def test_actigraphy_telemetry_creation(db_session: AsyncSession):
    mission = Mission(name="Artemis IX", phase="LUNAR_ORBIT", duration_days=30, status="ACTIVE")
    crew = Crew(name="Vanguard Crew", callsign="VANGUARD", mission_type="SURFACE_EXPLORATION")
    mission.crews.append(crew)
    member = CrewMember(
        name="Cmdr. Elena Rostova",
        callsign="NOVA",
        role="COMMANDER",
        baselines={"resting_heart_rate": 62, "target_sleep_hours": 8.0},
    )
    crew.members.append(member)
    db_session.add(mission)
    await db_session.flush()

    member_id = member.id
    mission_id = mission.id
    await db_session.commit()

    now = datetime.now(timezone.utc)
    packet = ActigraphyTelemetry(
        crew_member_id=member_id,
        mission_id=mission_id,
        timestamp_met=12.5,
        recorded_at=now,
        sampling_interval_min=15,
        activity_count=180,
        estimated_state="AWAKE",
        heart_rate_bpm=68,
        heart_rate_variability_ms=62.5,
        skin_temperature_celsius=36.7,
        micro_arousal_detected=False,
        sync_status="ONLINE",
    )
    db_session.add(packet)
    await db_session.commit()
    await db_session.refresh(packet)

    assert packet.id is not None
    assert packet.crew_member_id == member_id
    assert packet.mission_id == mission_id
    assert packet.timestamp_met == 12.5
    assert packet.activity_count == 180
    assert packet.sync_status == "ONLINE"


@pytest.mark.asyncio
async def test_sleep_epoch_summary_creation(db_session: AsyncSession):
    mission = Mission(name="Artemis X", phase="TRANSIT", duration_days=10, status="ACTIVE")
    crew = Crew(name="Ares Crew", callsign="ARES", mission_type="TRANSIT")
    mission.crews.append(crew)
    member = CrewMember(
        name="Dr. Kenji Sato",
        callsign="RONIN",
        role="FLIGHT_ENGINEER",
        baselines={"resting_heart_rate": 60, "target_sleep_hours": 8.0},
    )
    crew.members.append(member)
    db_session.add(mission)
    await db_session.flush()

    member_id = member.id
    mission_id = mission.id
    await db_session.commit()

    epoch = SleepEpochSummary(
        crew_member_id=member_id,
        mission_id=mission_id,
        sleep_window_start_met=16.0,
        sleep_window_end_met=24.0,
        total_sleep_hours=7.5,
        nrem_hours=5.5,
        rem_hours=2.0,
        efficiency_percentage=93.5,
        latency_to_sleep_min=15,
        total_micro_arousals=3,
        circadian_phase_shift_hours=0.5,
    )
    db_session.add(epoch)
    await db_session.commit()
    await db_session.refresh(epoch)

    assert epoch.id is not None
    assert epoch.total_sleep_hours == 7.5
    assert epoch.efficiency_percentage == 93.5
    assert epoch.total_micro_arousals == 3


@pytest.mark.asyncio
async def test_cascade_deletion(db_session: AsyncSession):
    mission = Mission(name="Cascade Test", phase="EARTH_ORBIT", duration_days=5, status="ACTIVE")
    crew = Crew(name="Cascade Crew", callsign="CASC", mission_type="ORBITAL")
    mission.crews.append(crew)
    member = CrewMember(
        name="Test Member",
        callsign="TEST",
        role="MISSION_SPECIALIST",
        baselines={},
    )
    crew.members.append(member)
    db_session.add(mission)
    await db_session.flush()

    member_id = member.id
    mission_id = mission.id
    await db_session.commit()

    packet = ActigraphyTelemetry(
        crew_member_id=member_id,
        mission_id=mission_id,
        timestamp_met=1.0,
        recorded_at=datetime.now(timezone.utc),
        sampling_interval_min=15,
        activity_count=50,
        estimated_state="RESTING",
    )
    epoch = SleepEpochSummary(
        crew_member_id=member_id,
        mission_id=mission_id,
        sleep_window_start_met=1.0,
        sleep_window_end_met=8.0,
        total_sleep_hours=7.0,
        nrem_hours=5.0,
        rem_hours=2.0,
        efficiency_percentage=90.0,
        latency_to_sleep_min=10,
        total_micro_arousals=2,
    )
    db_session.add_all([packet, epoch])
    await db_session.commit()

    # Re-enable PRAGMA foreign_keys for new transaction if needed
    await db_session.execute(text("PRAGMA foreign_keys = ON;"))

    # Delete Mission
    mission_to_del = await db_session.get(Mission, mission_id)
    await db_session.delete(mission_to_del)
    await db_session.commit()

    # Verify child telemetry records are deleted via cascade
    res_packets = await db_session.execute(
        select(ActigraphyTelemetry).where(ActigraphyTelemetry.crew_member_id == member_id)
    )
    assert len(list(res_packets.scalars().all())) == 0

    res_epochs = await db_session.execute(
        select(SleepEpochSummary).where(SleepEpochSummary.crew_member_id == member_id)
    )
    assert len(list(res_epochs.scalars().all())) == 0
