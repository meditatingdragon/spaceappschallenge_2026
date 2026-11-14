from __future__ import annotations
from datetime import datetime, timezone, timedelta
from typing import List
from uuid import UUID
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from app.models.assessment import HealthAssessment
from app.models.alert import HealthAlert
from app.models.roster import CrewMember, Mission
from app.schemas.assistant import ProactivePromptRead
from app.services.roster_service import get_crew_member_by_id


async def evaluate_proactive_prompts(
    db: AsyncSession, crew_member_id: UUID
) -> List[ProactivePromptRead]:
    member = await get_crew_member_by_id(db, crew_member_id)
    now = datetime.now(timezone.utc)
    prompts: List[ProactivePromptRead] = []

    # Get mission_id for member
    mission_id = None
    if member.crew and member.crew.mission_id:
        mission_id = member.crew.mission_id
    else:
        # Fallback to first mission if unassigned
        first_mission = await db.scalar(select(Mission.id).limit(1))
        mission_id = first_mission

    if not mission_id:
        return prompts

    # Fetch all assessments for member
    res = await db.execute(
        select(HealthAssessment)
        .where(HealthAssessment.crew_member_id == crew_member_id)
        .order_by(HealthAssessment.submitted_at.desc())
    )
    assessments = list(res.scalars().all())

    latest_daily = next((a for a in assessments if a.assessment_type == "DAILY"), None)
    latest_eva = next((a for a in assessments if a.assessment_type == "EVA"), None)
    latest_fatigue = next((a for a in assessments if a.assessment_type == "FATIGUE"), None)

    # 1. Overdue Daily Health Check
    daily_overdue = False
    if not latest_daily:
        daily_overdue = True
    else:
        sub_time = latest_daily.submitted_at
        if sub_time.tzinfo is None:
            sub_time = sub_time.replace(tzinfo=timezone.utc)
        if (now - sub_time) > timedelta(hours=24):
            daily_overdue = True

    if daily_overdue:
        prompts.append(
            ProactivePromptRead(
                crew_member_id=crew_member_id,
                mission_id=mission_id,
                prompt_type="OVERDUE_DAILY",
                message=f"Good day, {member.name}. Your daily health check has not been recorded for the current cycle. Ready to record your vitals?",
                target_route="/assessments/daily",
                priority="HIGH",
            )
        )

    # 2. Upcoming EVA readiness prompt
    if not latest_eva or latest_eva.status != "READY":
        eva_msg = (
            f"Astronaut {member.callsign}, your EVA readiness gate is pending clearance. Please complete your pre-EVA vitals assessment."
            if not latest_eva
            else f"Astronaut {member.callsign}, your latest EVA status is {latest_eva.status}. Update your pre-breathe vitals before airlock operations."
        )
        prompts.append(
            ProactivePromptRead(
                crew_member_id=crew_member_id,
                mission_id=mission_id,
                prompt_type="UPCOMING_EVA",
                message=eva_msg,
                target_route="/assessments/eva",
                priority="CRITICAL" if (latest_eva and latest_eva.status == "NOT_READY") else "HIGH",
            )
        )

    # 3. Fatigue readiness prompt
    fatigue_due = False
    if not latest_fatigue:
        fatigue_due = True
    elif latest_fatigue.score < 60.0:
        fatigue_due = True
    else:
        sub_time = latest_fatigue.submitted_at
        if sub_time.tzinfo is None:
            sub_time = sub_time.replace(tzinfo=timezone.utc)
        if (now - sub_time) > timedelta(hours=48):
            fatigue_due = True

    if fatigue_due:
        prompts.append(
            ProactivePromptRead(
                crew_member_id=crew_member_id,
                mission_id=mission_id,
                prompt_type="FATIGUE_CHECK",
                message=f"{member.callsign}, your cognitive fatigue tracker suggests updating your sleep and reaction time log.",
                target_route="/assessments/fatigue",
                priority="HIGH" if (latest_fatigue and latest_fatigue.score < 60.0) else "NORMAL",
            )
        )

    # 4. Unacknowledged Alerts Follow-up
    unack_alert = await db.scalar(
        select(HealthAlert)
        .where(
            HealthAlert.crew_member_id == crew_member_id,
            HealthAlert.acknowledged == False,
        )
        .order_by(HealthAlert.created_at.desc())
        .limit(1)
    )
    if unack_alert:
        prompts.append(
            ProactivePromptRead(
                crew_member_id=crew_member_id,
                mission_id=mission_id,
                prompt_type="ALERT_FOLLOW_UP",
                message=f"Attention {member.callsign}: You have an active {unack_alert.severity} alert regarding {unack_alert.category}. Recommended action: {unack_alert.recommended_action}",
                target_route="/dashboard",
                priority="CRITICAL" if unack_alert.severity in ("CRITICAL", "ELEVATED") else "HIGH",
            )
        )

    return prompts

