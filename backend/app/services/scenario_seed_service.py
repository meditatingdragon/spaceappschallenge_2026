from __future__ import annotations
import logging
from typing import Any, Dict, List, Optional
from uuid import UUID
from sqlalchemy import delete, select
from sqlalchemy.ext.asyncio import AsyncSession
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
from app.schemas.roster import normalize_crew_role
from app.scenarios.catalog import get_scenario_by_id, list_all_scenarios
from app.scenarios.schemas import ScenarioManifest

logger = logging.getLogger(__name__)


class ScenarioSeedService:
    @staticmethod
    async def clean_mission_by_name(db: AsyncSession, mission_name: str) -> int:
        """Removes existing mission(s) matching the given name and cascadingly clears related records."""
        stmt = select(Mission).where(Mission.name == mission_name)
        res = await db.execute(stmt)
        missions = res.scalars().all()
        count = len(missions)
        for m in missions:
            await db.delete(m)
        if count > 0:
            await db.commit()
            logger.info("Cleared %d existing mission(s) named '%s'", count, mission_name)
        return count

    @staticmethod
    async def reset_all_simulation_data(db: AsyncSession) -> int:
        """Resets all simulation records by removing missions associated with the simulation scenario catalog."""
        manifests = list_all_scenarios()
        simulation_mission_names = {m.mission.name for m in manifests}

        total_cleared = 0
        for name in simulation_mission_names:
            stmt = select(Mission).where(Mission.name == name)
            res = await db.execute(stmt)
            missions = res.scalars().all()
            for m in missions:
                await db.delete(m)
                total_cleared += 1

        await db.commit()
        logger.info("Reset all simulation scenarios, cleared %d mission(s).", total_cleared)
        return total_cleared

    @staticmethod
    async def seed_scenario(
        db: AsyncSession,
        scenario_id: str,
        reset_existing: bool = False,
        activate_mission: bool = True,
    ) -> Dict[str, Any]:
        """Atomically inserts records for a simulation scenario following topological dependencies."""
        manifest: Optional[ScenarioManifest] = get_scenario_by_id(scenario_id)
        if not manifest:
            raise ValueError(f"Scenario with ID '{scenario_id}' was not found in the catalog.")

        try:
            # 1. Optionally clear existing records for this mission name
            if reset_existing:
                await ScenarioSeedService.clean_mission_by_name(db, manifest.mission.name)

            # 2. Insert or find existing Mission
            stmt = select(Mission).where(Mission.name == manifest.mission.name)
            res = await db.execute(stmt)
            mission = res.scalars().first()

            if not mission:
                mission = Mission(
                    name=manifest.mission.name,
                    phase=manifest.mission.phase,
                    duration_hours=manifest.mission.duration_hours,
                    duration_days=max(1, manifest.mission.duration_hours // 24),
                    comm_delay_sec=manifest.mission.comm_delay_sec,
                    status="ACTIVE" if activate_mission else manifest.mission.status,
                )
                db.add(mission)
                await db.flush()
            elif activate_mission and mission.status != "ACTIVE":
                mission.status = "ACTIVE"
                await db.flush()

            # 3. Insert or find MissionProfile
            profile = None
            if manifest.mission_profile:
                profile_stmt = select(MissionProfile).where(MissionProfile.mission_id == mission.id)
                p_res = await db.execute(profile_stmt)
                profile = p_res.scalars().first()

                if not profile:
                    profile = MissionProfile(
                        mission_id=mission.id,
                        eclss_description=manifest.mission_profile.eclss_description,
                        cabin_nominal_pressure_kpa=manifest.mission_profile.cabin_nominal_pressure_kpa,
                        o2_percentage=manifest.mission_profile.o2_percentage,
                        co2_partial_pressure_mmhg=manifest.mission_profile.co2_partial_pressure_mmhg,
                        cabin_temperature_celsius=manifest.mission_profile.cabin_temperature_celsius,
                        relative_humidity_percentage=manifest.mission_profile.relative_humidity_percentage,
                        mission_locations=manifest.mission_profile.mission_locations,
                    )
                    db.add(profile)
                    await db.flush()

                # SpaceEnvironment
                if manifest.space_environment:
                    se_stmt = select(SpaceEnvironment).where(SpaceEnvironment.profile_id == profile.id)
                    se_res = await db.execute(se_stmt)
                    se = se_res.scalars().first()

                    if not se:
                        se_data = manifest.space_environment
                        surface_temp = se_data.surface_temperature_kelvin
                        if surface_temp is None:
                            surface_temp = (
                                (se_data.ambient_temp_celsius_max + 273.15)
                                if se_data.ambient_temp_celsius_max is not None
                                else 220.0
                            )
                        temp_grad = (
                            se_data.temperature_gradient_k_per_hr
                            if se_data.temperature_gradient_k_per_hr is not None
                            else se_data.thermal_gradient_celsius_per_hour
                        )
                        dust_idx = (
                            se_data.dust_particulate_index
                            if se_data.dust_particulate_index > 0
                            else (
                                se_data.regolith_dust_hazard_index * 10.0
                                if se_data.regolith_dust_hazard_index <= 10.0
                                else se_data.regolith_dust_hazard_index
                            )
                        )
                        rad_msv = (
                            se_data.cosmic_radiation_gcr_msv_day
                            if se_data.cosmic_radiation_gcr_msv_day > 0
                            else se_data.gcr_radiation_msv_per_day
                        )
                        grav = (
                            se_data.gravity_profile_g
                            if se_data.gravity_profile_g > 0
                            else se_data.fractional_gravity_g
                        )
                        flux = (
                            se_data.micrometeoroid_flux
                            if se_data.micrometeoroid_flux > 0
                            else (
                                se_data.micrometeoroid_flux_per_m2_year / 365.25
                                if se_data.micrometeoroid_flux_per_m2_year
                                else 0.002
                            )
                        )
                        lon = (
                            se_data.surface_location_lon
                            if se_data.surface_location_lon is not None
                            else se_data.surface_location_lng
                        )

                        se = SpaceEnvironment(
                            profile_id=profile.id,
                            surface_location_lat=se_data.surface_location_lat,
                            surface_location_lon=lon,
                            surface_location_name=se_data.surface_location_name,
                            surface_temperature_kelvin=surface_temp,
                            temperature_gradient_k_per_hr=temp_grad,
                            micrometeoroid_flux=flux,
                            dust_particulate_index=dust_idx,
                            cosmic_radiation_gcr_msv_day=rad_msv,
                            gravity_profile_g=grav,
                        )
                        db.add(se)

                # Tasks
                for task_data in manifest.mission_tasks:
                    t_id = task_data.task_id or f"TASK-{task_data.order_index:03d}"
                    t_stmt = select(MissionTask).where(
                        MissionTask.profile_id == profile.id,
                        MissionTask.task_id == t_id,
                    )
                    t_res = await db.execute(t_stmt)
                    if not t_res.scalars().first():
                        task = MissionTask(
                            profile_id=profile.id,
                            task_id=t_id,
                            title=task_data.title or task_data.task_name or "Mission Task",
                            description=task_data.description,
                            priority=task_data.priority,
                            estimated_duration_hours=task_data.estimated_duration_hours,
                            assigned_roles=(
                                task_data.assigned_roles
                                if task_data.assigned_roles
                                else ([task_data.assigned_role] if task_data.assigned_role else ["Commander"])
                            ),
                            phase=task_data.phase,
                            order_index=task_data.order_index,
                        )
                        db.add(task)

                # Schedule Events
                for event_data in manifest.schedule_events:
                    e_id = event_data.event_id or f"EVT-{int(event_data.scheduled_met_hours)}H"
                    e_stmt = select(ScheduleEvent).where(
                        ScheduleEvent.profile_id == profile.id,
                        ScheduleEvent.event_id == e_id,
                    )
                    e_res = await db.execute(e_stmt)
                    if not e_res.scalars().first():
                        event = ScheduleEvent(
                            profile_id=profile.id,
                            event_id=e_id,
                            title=event_data.title or event_data.event_name or "Schedule Event",
                            description=event_data.description,
                            event_type=event_data.event_type,
                            severity_risk_level=event_data.severity_risk_level,
                            scheduled_met_hours=event_data.scheduled_met_hours,
                            estimated_duration_hours=(
                                event_data.estimated_duration_hours or event_data.duration_hours
                            ),
                            requires_pre_objective_screening=(
                                event_data.requires_pre_objective_screening
                                if event_data.requires_pre_objective_screening is not None
                                else event_data.screening_required
                            ),
                            pre_screening_lead_time_hours=(
                                event_data.pre_screening_lead_time_hours
                                if event_data.pre_screening_lead_time_hours is not None
                                else event_data.screening_lead_time_hours
                            ),
                        )
                        db.add(event)
                await db.flush()

            # 4. Insert or find Crew
            crew_name = manifest.crew.get("name", "Artemis Expedition Unit Alpha")
            crew_stmt = select(Crew).where(Crew.mission_id == mission.id, Crew.name == crew_name)
            c_res = await db.execute(crew_stmt)
            crew = c_res.scalars().first()

            if not crew:
                crew = Crew(
                    mission_id=mission.id,
                    name=crew_name,
                    callsign=manifest.crew.get("callsign", "Valkyrie Lead"),
                    mission_type=manifest.crew.get("mission_type", "SURFACE_EXPLORATION"),
                )
                db.add(crew)
                await db.flush()

            # 5. Insert or find CrewMembers
            member_lookup: Dict[str, CrewMember] = {}
            for m_data in manifest.crew_members:
                m_stmt = select(CrewMember).where(
                    CrewMember.crew_id == crew.id,
                    CrewMember.name == m_data.name,
                )
                m_res = await db.execute(m_stmt)
                member = m_res.scalars().first()

                if not member:
                    role_enum = normalize_crew_role(m_data.role)
                    role_str = role_enum.value if hasattr(role_enum, "value") else str(role_enum)
                    member = CrewMember(
                        crew_id=crew.id,
                        name=m_data.name,
                        callsign=m_data.callsign,
                        role=role_str,
                        baselines=m_data.baselines,
                    )
                    db.add(member)
                    await db.flush()
                member_lookup[m_data.name] = member

            primary_member = (
                member_lookup.get(manifest.metadata.primary_astronaut)
                or list(member_lookup.values())[0]
            )

            # 6. Insert HealthAssessments
            assessment_ids: List[UUID] = []
            for a_data in manifest.assessments:
                target_member = member_lookup.get(a_data.crew_member_name, primary_member)
                assessment = HealthAssessment(
                    crew_member_id=target_member.id,
                    mission_id=mission.id,
                    assessment_type=a_data.assessment_type,
                    metrics=a_data.metrics,
                    score=a_data.score,
                    status=a_data.status,
                    limiting_factors=a_data.limiting_factors,
                    hrp_risk_tags=a_data.hrp_risk_tags,
                )
                db.add(assessment)
                await db.flush()
                assessment_ids.append(assessment.id)

            # 7. Insert HealthAlerts
            alert_ids: List[UUID] = []
            for alert_data in manifest.alerts:
                target_member = member_lookup.get(alert_data.crew_member_name, primary_member)
                source_assessment_id = assessment_ids[0] if assessment_ids else None
                alert = HealthAlert(
                    mission_id=mission.id,
                    crew_member_id=target_member.id,
                    source_assessment_id=source_assessment_id,
                    severity=alert_data.severity,
                    category=alert_data.category,
                    message=alert_data.message,
                    recommended_action=alert_data.recommended_action,
                    acknowledged=alert_data.acknowledged,
                )
                db.add(alert)
                await db.flush()
                alert_ids.append(alert.id)

            # 8. Insert Notifications
            notification_ids: List[UUID] = []
            for notif_data in manifest.notifications:
                target_member = member_lookup.get(notif_data.crew_member_name, primary_member)
                linked_alert_id = alert_ids[0] if alert_ids else None
                notif = Notification(
                    mission_id=mission.id,
                    crew_member_id=target_member.id,
                    alert_id=linked_alert_id,
                    title=notif_data.title,
                    body=notif_data.body,
                    channel=notif_data.channel,
                    is_read=notif_data.is_read,
                )
                db.add(notif)
                await db.flush()
                notification_ids.append(notif.id)

            # 9. Insert AssistantTurns
            turn_ids: List[UUID] = []
            for turn_data in manifest.assistant_turns:
                target_member = member_lookup.get(turn_data.crew_member_name, primary_member)
                tool_actions_list = (
                    [turn_data.tool_actions]
                    if isinstance(turn_data.tool_actions, dict)
                    else turn_data.tool_actions
                )
                turn = AssistantTurn(
                    mission_id=mission.id,
                    crew_member_id=target_member.id,
                    role=turn_data.role.upper(),
                    transcript=turn_data.transcript,
                    tool_actions=tool_actions_list,
                )
                db.add(turn)
                await db.flush()
                turn_ids.append(turn.id)

            await db.commit()

            return {
                "success": True,
                "scenario_id": scenario_id,
                "mission_id": mission.id,
                "crew_id": crew.id,
                "crew_member_ids": [m.id for m in member_lookup.values()],
                "assessment_ids": assessment_ids,
                "alert_ids": alert_ids,
                "notification_ids": notification_ids,
                "assistant_turn_id": turn_ids[0] if turn_ids else None,
                "message": f"Successfully applied simulation scenario '{scenario_id}'",
            }

        except Exception as e:
            await db.rollback()
            logger.error("Failed to seed scenario %s: %s", scenario_id, e)
            raise RuntimeError(f"Database error while seeding scenario '{scenario_id}': {e}") from e

    @staticmethod
    async def seed_all_scenarios(
        db: AsyncSession,
        reset_existing: bool = False,
    ) -> List[Dict[str, Any]]:
        """Seeds all scenarios registered in the catalog."""
        manifests = list_all_scenarios()
        results: List[Dict[str, Any]] = []

        if reset_existing:
            await ScenarioSeedService.reset_all_simulation_data(db)

        for manifest in manifests:
            res = await ScenarioSeedService.seed_scenario(
                db,
                manifest.metadata.scenario_id,
                reset_existing=False,
            )
            results.append(res)

        return results
