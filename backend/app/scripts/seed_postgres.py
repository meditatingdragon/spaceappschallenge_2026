from __future__ import annotations
import argparse
import json
import logging
import os
import sys
from datetime import datetime, timezone
from typing import Any, Dict, List, Optional
from uuid import UUID
from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession
from app.core.database import AsyncSessionLocal
from app.models.alert import HealthAlert, Notification
from app.models.assessment import HealthAssessment
from app.models.assistant import AssistantTurn
from app.models.mission_profile import (
    MissionProfile,
    MissionTask,
    ScheduleEvent,
    SpaceEnvironment,
)
from app.models.roster import Crew, CrewMember, Mission
from app.models.telemetry import ActigraphyTelemetry, SleepEpochSummary
from app.schemas.roster import normalize_crew_role

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
    handlers=[logging.StreamHandler(sys.stdout)],
)
logger = logging.getLogger("seed_postgres")


def parse_uuid(val: Any) -> Optional[UUID]:
    if not val:
        return None
    if isinstance(val, UUID):
        return val
    return UUID(str(val))


def parse_dt(val: Any) -> Optional[datetime]:
    if not val:
        return None
    if isinstance(val, datetime):
        return val
    try:
        return datetime.fromisoformat(str(val))
    except Exception:
        return None


def parse_json(val: Any) -> Any:
    if val is None:
        return None
    if isinstance(val, (dict, list)):
        return val
    if isinstance(val, str):
        try:
            return json.loads(val)
        except Exception:
            return val
    return val


async def is_already_seeded(session: AsyncSession) -> bool:
    """Check if the database already contains seeded missions or crews."""
    stmt_mission = select(select(Mission.id).limit(1).exists())
    res_mission = await session.execute(stmt_mission)
    if res_mission.scalar():
        return True

    stmt_crew = select(select(Crew.id).limit(1).exists())
    res_crew = await session.execute(stmt_crew)
    if res_crew.scalar():
        return True

    return False


async def seed_from_json(session: AsyncSession, json_path: str, force: bool = False) -> Dict[str, int]:
    if not os.path.exists(json_path):
        logger.warning("Seed file not found: %s", json_path)
        return {}

    # Check if database already has seed data
    if not force and await is_already_seeded(session):
        logger.info("Database already contains seeded records. Skipping seed to prevent duplicate data.")
        return {}

    with open(json_path, "r", encoding="utf-8") as f:
        data = json.load(f)

    stats: Dict[str, int] = {}

    # 1. Missions
    for item in data.get("missions", []):
        m_id = parse_uuid(item["id"])
        stmt = select(Mission).where((Mission.id == m_id) | (Mission.name == item["name"]))
        res = await session.execute(stmt)
        existing = res.scalars().first()
        if not existing:
            m = Mission(
                id=m_id,
                name=item["name"],
                phase=item["phase"],
                duration_days=int(item["duration_days"]),
                duration_hours=int(item["duration_hours"]) if item.get("duration_hours") is not None else int(item["duration_days"]) * 24,
                comm_delay_sec=int(item.get("comm_delay_sec", 0)),
                status=item.get("status", "PLANNED"),
                launch_time=parse_dt(item.get("launch_time")),
                end_time=parse_dt(item.get("end_time")),
                simulated_met_seconds=int(item["simulated_met_seconds"]) if item.get("simulated_met_seconds") is not None else (482590 if item.get("status") in ["ACTIVE", "PLANNED"] else None),
                created_at=parse_dt(item.get("created_at")) or datetime.now(timezone.utc),
            )
            session.add(m)
            stats["missions"] = stats.get("missions", 0) + 1
    await session.flush()

    # 2. Crews
    for item in data.get("crews", []):
        c_id = parse_uuid(item["id"])
        m_id = parse_uuid(item.get("mission_id"))
        stmt = select(Crew).where((Crew.id == c_id) | ((Crew.mission_id == m_id) & (Crew.name == item["name"])))
        res = await session.execute(stmt)
        existing = res.scalars().first()
        if not existing:
            c = Crew(
                id=c_id,
                mission_id=m_id,
                name=item["name"],
                callsign=item["callsign"],
                mission_type=item["mission_type"],
                created_at=parse_dt(item.get("created_at")) or datetime.now(timezone.utc),
            )
            session.add(c)
            stats["crews"] = stats.get("crews", 0) + 1
    await session.flush()

    # 3. Crew Members
    for item in data.get("crew_members", []):
        cm_id = parse_uuid(item["id"])
        c_id = parse_uuid(item.get("crew_id"))
        stmt = select(CrewMember).where((CrewMember.id == cm_id) | ((CrewMember.crew_id == c_id) & (CrewMember.name == item["name"])))
        res = await session.execute(stmt)
        existing = res.scalars().first()
        if not existing:
            cm = CrewMember(
                id=cm_id,
                crew_id=c_id,
                name=item["name"],
                callsign=item["callsign"],
                role=getattr(normalize_crew_role(item["role"]), "value", str(item["role"])),
                baselines=parse_json(item.get("baselines")) or {},
                created_at=parse_dt(item.get("created_at")) or datetime.now(timezone.utc),
            )
            session.add(cm)
            stats["crew_members"] = stats.get("crew_members", 0) + 1
    await session.flush()

    # 4. Mission Profiles (unique constraint on mission_id)
    for item in data.get("mission_profiles", []):
        mp_id = parse_uuid(item["id"])
        m_id = parse_uuid(item["mission_id"])
        stmt = select(MissionProfile).where((MissionProfile.id == mp_id) | (MissionProfile.mission_id == m_id))
        res = await session.execute(stmt)
        existing = res.scalars().first()
        if not existing:
            mp = MissionProfile(
                id=mp_id,
                mission_id=m_id,
                eclss_description=item.get("eclss_description", "Standard ECLSS profile"),
                mission_locations=parse_json(item.get("mission_locations")) or [],
                cabin_nominal_pressure_kpa=float(item.get("cabin_nominal_pressure_kpa", 101.3)),
                o2_percentage=float(item.get("o2_percentage", 21.0)),
                co2_partial_pressure_mmhg=float(item.get("co2_partial_pressure_mmhg", 2.5)),
                cabin_temperature_celsius=float(item.get("cabin_temperature_celsius", 21.0)),
                relative_humidity_percentage=float(item.get("relative_humidity_percentage", 45.0)),
                created_at=parse_dt(item.get("created_at")) or datetime.now(timezone.utc),
                updated_at=parse_dt(item.get("updated_at")) or datetime.now(timezone.utc),
            )
            session.add(mp)
            stats["mission_profiles"] = stats.get("mission_profiles", 0) + 1
    await session.flush()

    # 5. Space Environments (unique constraint on profile_id)
    for item in data.get("space_environments", []):
        se_id = parse_uuid(item["id"])
        p_id = parse_uuid(item.get("profile_id"))
        stmt = select(SpaceEnvironment).where((SpaceEnvironment.id == se_id) | (SpaceEnvironment.profile_id == p_id))
        res = await session.execute(stmt)
        existing = res.scalars().first()
        if not existing:
            se = SpaceEnvironment(
                id=se_id,
                profile_id=p_id,
                surface_location_lat=float(item["surface_location_lat"]) if item.get("surface_location_lat") is not None else None,
                surface_location_lon=float(item["surface_location_lon"]) if item.get("surface_location_lon") is not None else None,
                surface_location_name=item.get("surface_location_name", "Surface Base"),
                surface_temperature_kelvin=float(item.get("surface_temperature_kelvin", 220.0)),
                temperature_gradient_k_per_hr=float(item.get("temperature_gradient_k_per_hr", 5.0)),
                micrometeoroid_flux=float(item.get("micrometeoroid_flux", 0.002)),
                dust_particulate_index=float(item.get("dust_particulate_index", 35.0)),
                cosmic_radiation_gcr_msv_day=float(item.get("cosmic_radiation_gcr_msv_day", 0.45)),
                gravity_profile_g=float(item.get("gravity_profile_g", 0.166)),
                created_at=parse_dt(item.get("created_at")) or datetime.now(timezone.utc),
            )
            session.add(se)
            stats["space_environments"] = stats.get("space_environments", 0) + 1
    await session.flush()

    # 6. Mission Tasks
    for item in data.get("mission_tasks", []):
        mt_id = parse_uuid(item["id"])
        p_id = parse_uuid(item.get("profile_id"))
        t_id = item.get("task_id", f"TSK-{item.get('order_index', 0)}")
        stmt = select(MissionTask).where((MissionTask.id == mt_id) | ((MissionTask.profile_id == p_id) & (MissionTask.task_id == t_id)))
        res = await session.execute(stmt)
        existing = res.scalars().first()
        if not existing:
            mt = MissionTask(
                id=mt_id,
                profile_id=p_id,
                task_id=t_id,
                title=item["title"],
                description=item.get("description"),
                priority=item.get("priority", "MEDIUM"),
                estimated_duration_hours=float(item.get("estimated_duration_hours", 1.0)),
                assigned_roles=parse_json(item.get("assigned_roles")) or [],
                phase=item.get("phase", "LUNAR_SURFACE"),
                order_index=int(item.get("order_index", 0)),
                created_at=parse_dt(item.get("created_at")) or datetime.now(timezone.utc),
            )
            session.add(mt)
            stats["mission_tasks"] = stats.get("mission_tasks", 0) + 1
    await session.flush()

    # 7. Schedule Events
    for item in data.get("schedule_events", []):
        se_id = parse_uuid(item["id"])
        p_id = parse_uuid(item.get("profile_id"))
        e_id = item.get("event_id", "EVT-01")
        stmt = select(ScheduleEvent).where((ScheduleEvent.id == se_id) | ((ScheduleEvent.profile_id == p_id) & (ScheduleEvent.event_id == e_id)))
        res = await session.execute(stmt)
        existing = res.scalars().first()
        if not existing:
            event = ScheduleEvent(
                id=se_id,
                profile_id=p_id,
                event_id=e_id,
                title=item["title"],
                description=item.get("description"),
                event_type=item.get("event_type", "EVA"),
                severity_risk_level=item.get("severity_risk_level", "ROUTINE"),
                scheduled_met_hours=float(item.get("scheduled_met_hours", 0.0)),
                estimated_duration_hours=float(item.get("estimated_duration_hours", 1.0)),
                requires_pre_objective_screening=bool(item.get("requires_pre_objective_screening", False)),
                pre_screening_lead_time_hours=float(item.get("pre_screening_lead_time_hours", 24.0)),
                created_at=parse_dt(item.get("created_at")) or datetime.now(timezone.utc),
            )
            session.add(event)
            stats["schedule_events"] = stats.get("schedule_events", 0) + 1
    await session.flush()

    # 8. Health Assessments
    for item in data.get("health_assessments", []):
        ha_id = parse_uuid(item["id"])
        existing = await session.get(HealthAssessment, ha_id)
        if not existing:
            ha = HealthAssessment(
                id=ha_id,
                crew_member_id=parse_uuid(item["crew_member_id"]),
                mission_id=parse_uuid(item["mission_id"]),
                assessment_type=item["assessment_type"],
                metrics=parse_json(item.get("metrics")) or {},
                score=float(item.get("score", 100.0)),
                status=item.get("status", "READY"),
                limiting_factors=parse_json(item.get("limiting_factors")) or [],
                hrp_risk_tags=parse_json(item.get("hrp_risk_tags")) or [],
                submitted_at=parse_dt(item.get("submitted_at")) or datetime.now(timezone.utc),
            )
            session.add(ha)
            stats["health_assessments"] = stats.get("health_assessments", 0) + 1
    await session.flush()

    # 9. Health Alerts
    for item in data.get("health_alerts", []):
        al_id = parse_uuid(item["id"])
        existing = await session.get(HealthAlert, al_id)
        if not existing:
            al = HealthAlert(
                id=al_id,
                mission_id=parse_uuid(item["mission_id"]),
                crew_member_id=parse_uuid(item["crew_member_id"]),
                source_assessment_id=parse_uuid(item.get("source_assessment_id")),
                severity=item["severity"],
                category=item["category"],
                message=item["message"],
                recommended_action=item.get("recommended_action", ""),
                acknowledged=bool(item.get("acknowledged", False)),
                created_at=parse_dt(item.get("created_at")) or datetime.now(timezone.utc),
            )
            session.add(al)
            stats["health_alerts"] = stats.get("health_alerts", 0) + 1
    await session.flush()

    # 10. Notifications
    for item in data.get("notifications", []):
        n_id = parse_uuid(item["id"])
        existing = await session.get(Notification, n_id)
        if not existing:
            n = Notification(
                id=n_id,
                mission_id=parse_uuid(item["mission_id"]),
                crew_member_id=parse_uuid(item["crew_member_id"]),
                alert_id=parse_uuid(item.get("alert_id")),
                title=item["title"],
                body=item.get("body") or item.get("message", ""),
                channel=item.get("channel", "UI"),
                is_read=bool(item.get("is_read", False)),
                created_at=parse_dt(item.get("created_at")) or datetime.now(timezone.utc),
            )
            session.add(n)
            stats["notifications"] = stats.get("notifications", 0) + 1
    await session.flush()

    # 11. Assistant Turns
    for item in data.get("assistant_turns", []):
        at_id = parse_uuid(item["id"])
        existing = await session.get(AssistantTurn, at_id)
        if not existing:
            at = AssistantTurn(
                id=at_id,
                mission_id=parse_uuid(item["mission_id"]),
                crew_member_id=parse_uuid(item["crew_member_id"]),
                role=item["role"],
                transcript=item.get("transcript") or item.get("content", ""),
                tool_actions=parse_json(item.get("tool_actions")) or parse_json(item.get("actions")) or [],
                created_at=parse_dt(item.get("created_at")) or datetime.now(timezone.utc),
            )
            session.add(at)
            stats["assistant_turns"] = stats.get("assistant_turns", 0) + 1
    await session.flush()

    # 12. Actigraphy Telemetry
    for item in data.get("actigraphy_telemetry", []):
        act_id = parse_uuid(item["id"])
        existing = await session.get(ActigraphyTelemetry, act_id)
        if not existing:
            act = ActigraphyTelemetry(
                id=act_id,
                crew_member_id=parse_uuid(item["crew_member_id"]),
                mission_id=parse_uuid(item["mission_id"]),
                timestamp_met=float(item["timestamp_met"]),
                recorded_at=parse_dt(item["recorded_at"]) or datetime.now(timezone.utc),
                sampling_interval_min=int(item.get("sampling_interval_min", 15)),
                activity_count=int(item.get("activity_count", 0)),
                estimated_state=item.get("estimated_state", "AWAKE"),
                heart_rate_bpm=int(item["heart_rate_bpm"]) if item.get("heart_rate_bpm") is not None else None,
                heart_rate_variability_ms=float(item["heart_rate_variability_ms"]) if item.get("heart_rate_variability_ms") is not None else None,
                skin_temperature_celsius=float(item["skin_temperature_celsius"]) if item.get("skin_temperature_celsius") is not None else None,
                micro_arousal_detected=bool(item.get("micro_arousal_detected", False)),
                sync_status=item.get("sync_status", "ONLINE"),
            )
            session.add(act)
            stats["actigraphy_telemetry"] = stats.get("actigraphy_telemetry", 0) + 1
    await session.flush()

    # 13. Sleep Epoch Summaries
    for item in data.get("sleep_epoch_summaries", []):
        ep_id = parse_uuid(item["id"])
        existing = await session.get(SleepEpochSummary, ep_id)
        if not existing:
            ep = SleepEpochSummary(
                id=ep_id,
                crew_member_id=parse_uuid(item["crew_member_id"]),
                mission_id=parse_uuid(item["mission_id"]),
                sleep_window_start_met=float(item["sleep_window_start_met"]),
                sleep_window_end_met=float(item["sleep_window_end_met"]),
                total_sleep_hours=float(item.get("total_sleep_hours", 0.0)),
                nrem_hours=float(item.get("nrem_hours", 0.0)),
                rem_hours=float(item.get("rem_hours", 0.0)),
                efficiency_percentage=float(item.get("efficiency_percentage", 0.0)),
                latency_to_sleep_min=int(item.get("latency_to_sleep_min", 0)),
                total_micro_arousals=int(item.get("total_micro_arousals", 0)),
                circadian_phase_shift_hours=float(item.get("circadian_phase_shift_hours", 0.0)),
                created_at=parse_dt(item.get("created_at")) or datetime.now(timezone.utc),
            )
            session.add(ep)
            stats["sleep_epoch_summaries"] = stats.get("sleep_epoch_summaries", 0) + 1

    await session.commit()
    return stats


async def main() -> None:
    parser = argparse.ArgumentParser(description="Seed initial PostgreSQL data from JSON export.")
    parser.add_argument(
        "--force",
        action="store_true",
        help="Force seeding even if records already exist in the database.",
    )
    args = parser.parse_args()

    seed_file = os.path.join(
        os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
        "seeds",
        "data_export.json",
    )
    logger.info("Checking database seed status...")
    async with AsyncSessionLocal() as session:
        if not args.force and await is_already_seeded(session):
            logger.info("Database is already seeded with initial data. Skipping seed operation.")
            return

        logger.info("Connecting to database and seeding from: %s", seed_file)
        stats = await seed_from_json(session, seed_file, force=args.force)
        logger.info("Database seeding complete. Ingested records: %s", stats)


if __name__ == "__main__":
    import asyncio
    asyncio.run(main())
