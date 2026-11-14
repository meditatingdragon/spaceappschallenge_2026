from __future__ import annotations
from datetime import datetime, timezone, timedelta
from typing import List
from uuid import UUID
from fastapi import HTTPException, status
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.alert import Notification
from app.models.assessment import HealthAssessment
from app.models.mission_profile import MissionProfile, ScheduleEvent
from app.models.roster import Crew, CrewMember, Mission
from app.schemas.mission_profile import ScreeningEvaluationResult


class ScheduleScreeningService:
    @staticmethod
    async def evaluate_mission_screenings(
        db: AsyncSession,
        mission_id: UUID,
        current_met_hours: float,
    ) -> ScreeningEvaluationResult:
        # 1. Verify mission exists
        mission = await db.get(Mission, mission_id)
        if not mission:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Mission with ID {mission_id} not found",
            )

        # 2. Fetch profile
        profile_res = await db.execute(
            select(MissionProfile).where(MissionProfile.mission_id == mission_id)
        )
        profile = profile_res.scalar_one_or_none()
        if not profile:
            return ScreeningEvaluationResult(
                mission_id=mission_id,
                evaluated_events=0,
                triggered_notifications=0,
                notifications_created=[],
            )

        # 3. Fetch screening-required events
        events_res = await db.execute(
            select(ScheduleEvent).where(
                ScheduleEvent.profile_id == profile.id,
                ScheduleEvent.requires_pre_objective_screening.is_(True),
            )
        )
        events = list(events_res.scalars().all())

        # 4. Fetch assigned crew members for this mission
        crews_res = await db.execute(
            select(Crew).where(Crew.mission_id == mission_id)
        )
        crews = list(crews_res.scalars().all())
        crew_members: List[CrewMember] = []
        for crew in crews:
            members_res = await db.execute(
                select(CrewMember).where(CrewMember.crew_id == crew.id)
            )
            crew_members.extend(members_res.scalars().all())

        now = datetime.now(timezone.utc)
        triggered_count = 0
        created_notification_ids: List[UUID] = []

        # 5. Evaluate each event against current MET
        for event in events:
            lead_window = event.scheduled_met_hours - event.pre_screening_lead_time_hours
            if lead_window <= current_met_hours < event.scheduled_met_hours:
                hours_remaining = event.scheduled_met_hours - current_met_hours
                severity = "CRITICAL" if hours_remaining <= 2.0 else "WARNING"
                channel = "VOICE" if severity == "CRITICAL" else "UI"
                req_type = "EVA" if event.event_type == "EVA" else "DAILY"

                for member in crew_members:
                    # Check if member completed the required assessment
                    assessments_res = await db.execute(
                        select(HealthAssessment)
                        .where(
                            HealthAssessment.crew_member_id == member.id,
                            HealthAssessment.assessment_type == req_type,
                        )
                        .order_by(HealthAssessment.submitted_at.desc())
                    )
                    latest_assessment = assessments_res.scalars().first()

                    has_completed = False
                    if latest_assessment and latest_assessment.submitted_at:
                        sub_time = latest_assessment.submitted_at
                        if sub_time.tzinfo is None:
                            sub_time = sub_time.replace(tzinfo=timezone.utc)
                        max_age = timedelta(hours=max(event.pre_screening_lead_time_hours, 24.0))
                        if (now - sub_time) <= max_age:
                            has_completed = True

                    if not has_completed:
                        notif_title = f"Pre-Objective Screening: {event.title}"
                        existing_notif_res = await db.execute(
                            select(Notification).where(
                                Notification.mission_id == mission_id,
                                Notification.crew_member_id == member.id,
                                Notification.title == notif_title,
                            )
                        )
                        if not existing_notif_res.scalar_one_or_none():
                            notif = Notification(
                                mission_id=mission_id,
                                crew_member_id=member.id,
                                title=notif_title,
                                body=(
                                    f"Mandatory health screening required. "
                                    f"{round(hours_remaining, 1)}h remaining before {event.title}."
                                ),
                                channel=channel,
                                is_read=False,
                            )
                            db.add(notif)
                            await db.flush()
                            created_notification_ids.append(notif.id)
                            triggered_count += 1

        await db.commit()

        return ScreeningEvaluationResult(
            mission_id=mission_id,
            evaluated_events=len(events),
            triggered_notifications=triggered_count,
            notifications_created=created_notification_ids,
        )
