from __future__ import annotations
from datetime import datetime, timezone
from typing import List, Tuple
from uuid import UUID
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from app.models.alert import HealthAlert
from app.models.assessment import HealthAssessment
from app.models.assistant import AssistantTurn
from app.models.roster import CrewMember, Mission
from app.schemas.assistant import (
    ActionType,
    AssistantChatRequest,
    AssistantChatResponse,
    DialogueRole,
    ToolAction,
)
from app.assistant.knowledge_base import lookup_hazard_guidance
from app.services.roster_service import get_crew_member_by_id, get_mission_by_id


async def generate_assistant_response(
    db: AsyncSession,
    payload: AssistantChatRequest,
) -> AssistantChatResponse:
    member = await get_crew_member_by_id(db, payload.crew_member_id)
    mission = await get_mission_by_id(db, payload.mission_id)

    # 1. Fetch recent member context
    res = await db.execute(
        select(HealthAssessment)
        .where(HealthAssessment.crew_member_id == payload.crew_member_id)
        .order_by(HealthAssessment.submitted_at.desc())
    )
    assessments = list(res.scalars().all())

    latest_eva = next((a for a in assessments if a.assessment_type == "EVA"), None)
    latest_daily = next((a for a in assessments if a.assessment_type == "DAILY"), None)
    latest_fatigue = next((a for a in assessments if a.assessment_type == "FATIGUE"), None)

    alerts_res = await db.execute(
        select(HealthAlert)
        .where(
            HealthAlert.crew_member_id == payload.crew_member_id,
            HealthAlert.acknowledged == False,
        )
        .order_by(HealthAlert.created_at.desc())
    )
    active_alerts = list(alerts_res.scalars().all())

    query_lower = payload.message.lower()
    tool_actions: List[ToolAction] = []
    status_summary = None

    # Intent routing:
    # A. EVA clearance
    if any(k in query_lower for k in ("eva", "spacewalk", "airlock", "suit", "cleared")):
        if latest_eva:
            status_summary = latest_eva.status
            if latest_eva.status == "READY":
                reply = (
                    f"{member.role} {member.callsign}, your pre-EVA vitals are nominal (Score: {latest_eva.score:.1f}/100). "
                    "You are currently CLEARED for extravehicular activity. Maintain suit hydration protocols."
                )
            elif latest_eva.status == "CAUTION":
                factors = ", ".join(latest_eva.limiting_factors or ["sub-optimal sleep or vitals"])
                reply = (
                    f"{member.callsign}, your latest EVA assessment status is CAUTION (Score: {latest_eva.score:.1f}/100). "
                    f"Limiting factors: {factors}. An updated assessment and flight surgeon review are recommended."
                )
                tool_actions.append(ToolAction(action=ActionType.NAVIGATE, target="/assessments/eva"))
            else:
                factors = ", ".join(latest_eva.limiting_factors or ["critical contraindications"])
                reply = (
                    f"Negative, {member.callsign}. You are NOT CLEARED for EVA (Status: NOT_READY). "
                    f"Contraindications detected: {factors}. Airlock depressurization is held."
                )
                tool_actions.append(ToolAction(action=ActionType.NAVIGATE, target="/assessments/eva"))
        else:
            status_summary = "NOT_READY"
            reply = (
                f"{member.callsign}, you do not have an active EVA readiness assessment logged for mission {mission.name}. "
                "Please record your pre-breathe metrics immediately to establish clearance."
            )
            tool_actions.append(ToolAction(action=ActionType.NAVIGATE, target="/assessments/eva"))

    # B. Daily Health & Vitals
    elif any(k in query_lower for k in ("vital", "daily", "blood pressure", "heart rate", "glucose", "temp")):
        if latest_daily:
            status_summary = latest_daily.status
            m = latest_daily.metrics or {}
            hr = m.get("heart_rate", "N/A")
            sys_bp = m.get("systolic_bp", "N/A")
            dia_bp = m.get("diastolic_bp", "N/A")
            reply = (
                f"{member.callsign}, your latest Daily Health assessment shows status {latest_daily.status} "
                f"with heart rate {hr} bpm and blood pressure {sys_bp}/{dia_bp} mmHg. "
                f"Composite wellness score: {latest_daily.score:.1f}/100."
            )
        else:
            status_summary = "OVERDUE"
            reply = (
                f"{member.callsign}, your daily vitals have not been logged today. "
                "Please take a moment to record your resting vitals and mood score."
            )
            tool_actions.append(ToolAction(action=ActionType.NAVIGATE, target="/assessments/daily"))

    # C. Fatigue & Sleep
    elif any(k in query_lower for k in ("fatigue", "sleep", "tired", "exhausted", "circadian", "reaction time")):
        if latest_fatigue:
            status_summary = latest_fatigue.status
            reply = (
                f"{member.callsign}, your fatigue score is {latest_fatigue.score:.1f}/100 (Status: {latest_fatigue.status}). "
                + (f"Limiting factors: {', '.join(latest_fatigue.limiting_factors)}. " if latest_fatigue.limiting_factors else "Cognitive alertness is within operational tolerance. ")
                + "Ensure you adhere to the habitat's circadian sleep cycle."
            )
        else:
            status_summary = "PENDING"
            reply = (
                f"{member.callsign}, no fatigue check is on file. Please complete your sleep debt and reaction time check."
            )
            tool_actions.append(ToolAction(action=ActionType.NAVIGATE, target="/assessments/fatigue"))

    # D. Active alerts inquiry
    elif any(k in query_lower for k in ("alert", "warning", "notification", "risk")):
        if active_alerts:
            top_alert = active_alerts[0]
            status_summary = top_alert.severity
            reply = (
                f"You have {len(active_alerts)} unacknowledged health alert(s). "
                f"Most urgent is {top_alert.severity} ({top_alert.category}): '{top_alert.message}'. "
                f"Action required: {top_alert.recommended_action}"
            )
            tool_actions.append(ToolAction(action=ActionType.NAVIGATE, target="/dashboard"))
        else:
            status_summary = "NOMINAL"
            reply = f"No active health alerts for {member.callsign}. All physiological monitoring parameters are currently nominal."

    # E. NASA HRP Knowledge Guidance (SANS, Radiation, Isolation, etc.)
    elif any(k in query_lower for k in ("sans", "radiation", "gravity", "microgravity", "hazard", "confinement", "co2")):
        guidance = lookup_hazard_guidance(payload.message)
        top = guidance[0]
        status_summary = "INFORMATIONAL"
        reply = (
            f"Regarding {top['title']}: {top['clinical_risks']} "
            f"NASA HRP standard countermeasure: {top['mitigation']}"
        )

    # F. General fallback conversation
    else:
        status_summary = "STANDBY"
        reply = (
            f"Greetings {member.role} {member.callsign}. I am your Mission Health AI Assistant for {mission.name}. "
            "I can assist with EVA clearance checks, daily vital telemetry, fatigue screening, and NASA HRP hazard mitigations. "
            "How can I assist your health protocol today?"
        )

    now = datetime.now(timezone.utc)

    # Persist dialogue turns
    user_turn = AssistantTurn(
        mission_id=payload.mission_id,
        crew_member_id=payload.crew_member_id,
        role=DialogueRole.USER.value,
        transcript=payload.message,
        tool_actions=[],
    )
    db.add(user_turn)

    actions_dict = [a.model_dump(mode="json") for a in tool_actions]
    assistant_turn = AssistantTurn(
        mission_id=payload.mission_id,
        crew_member_id=payload.crew_member_id,
        role=DialogueRole.ASSISTANT.value,
        transcript=reply,
        tool_actions=actions_dict,
    )
    db.add(assistant_turn)
    await db.commit()

    return AssistantChatResponse(
        reply=reply,
        status_summary=status_summary,
        tool_actions=tool_actions,
        created_at=now,
    )

