from __future__ import annotations
import re
from datetime import datetime, timezone
from typing import List, Optional, Tuple
from uuid import UUID
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from app.models.alert import HealthAlert
from app.models.assessment import HealthAssessment
from app.models.assistant import AssistantTurn
from app.models.roster import Crew, CrewMember, Mission
from app.schemas.assistant import (
    ActionType,
    AssistantChatRequest,
    AssistantChatResponse,
    DialogueRole,
    ToolAction,
)
from app.assistant.knowledge_base import lookup_hazard_guidance
from app.guidance.library import get_guidance_for_vital
from app.services.roster_service import get_crew_member_by_id, get_mission_by_id


async def generate_assistant_response(
    db: AsyncSession,
    payload: AssistantChatRequest,
) -> AssistantChatResponse:
    member: Optional[CrewMember] = None
    mission: Optional[Mission] = None

    if payload.crew_member_id:
        member = await db.get(CrewMember, payload.crew_member_id)
    if payload.mission_id:
        mission = await db.get(Mission, payload.mission_id)

    # If mission not provided but member has a crew, infer mission from crew
    if member and not mission and member.crew_id:
        crew = await db.get(Crew, member.crew_id)
        if crew and crew.mission_id:
            mission = await db.get(Mission, crew.mission_id)

    # If member not provided but mission provided, infer first crew member in that mission
    if mission and not member:
        crew_res = await db.execute(select(Crew).where(Crew.mission_id == mission.id))
        crews = list(crew_res.scalars().all())
        if crews:
            crew_ids = [c.id for c in crews]
            mem_res = await db.execute(
                select(CrewMember)
                .where(CrewMember.crew_id.in_(crew_ids))
                .order_by(CrewMember.created_at.asc())
            )
            member = mem_res.scalars().first()

    # If still neither provided, look up first available mission and member
    if not mission:
        m_res = await db.execute(select(Mission).order_by(Mission.created_at.desc()))
        mission = m_res.scalars().first()
    if not member:
        if mission:
            crew_res = await db.execute(select(Crew).where(Crew.mission_id == mission.id))
            crews = list(crew_res.scalars().all())
            if crews:
                crew_ids = [c.id for c in crews]
                mem_res = await db.execute(
                    select(CrewMember)
                    .where(CrewMember.crew_id.in_(crew_ids))
                    .order_by(CrewMember.created_at.asc())
                )
                member = mem_res.scalars().first()
        if not member:
            mem_res = await db.execute(select(CrewMember).order_by(CrewMember.created_at.desc()))
            member = mem_res.scalars().first()

    # If member found but mission still None, infer mission from member's crew
    if member and not mission and member.crew_id:
        crew = await db.get(Crew, member.crew_id)
        if crew and crew.mission_id:
            mission = await db.get(Mission, crew.mission_id)

    callsign = member.callsign if member else "Astronaut"
    role = member.role if member else "Crew Member"
    mission_name = mission.name if mission else "Space Mission"

    # 1. Fetch recent member context if member exists
    assessments: List[HealthAssessment] = []
    active_alerts: List[HealthAlert] = []

    if member:
        res = await db.execute(
            select(HealthAssessment)
            .where(HealthAssessment.crew_member_id == member.id)
            .order_by(HealthAssessment.submitted_at.desc())
        )
        assessments = list(res.scalars().all())

        alerts_res = await db.execute(
            select(HealthAlert)
            .where(
                HealthAlert.crew_member_id == member.id,
                HealthAlert.acknowledged == False,
            )
            .order_by(HealthAlert.created_at.desc())
        )
        active_alerts = list(alerts_res.scalars().all())

    latest_eva = next((a for a in assessments if a.assessment_type == "EVA"), None)
    latest_daily = next((a for a in assessments if a.assessment_type == "DAILY"), None)
    latest_fatigue = next((a for a in assessments if a.assessment_type == "FATIGUE"), None)

    # Fetch recent turns for coaching session detection
    active_coaching_payload = None
    if member:
        recent_turn_res = await db.execute(
            select(AssistantTurn)
            .where(
                AssistantTurn.crew_member_id == member.id,
                AssistantTurn.role == DialogueRole.ASSISTANT.value,
            )
            .order_by(AssistantTurn.created_at.desc())
            .limit(1)
        )
        last_turn = recent_turn_res.scalars().first()
        if last_turn and last_turn.tool_actions:
            for act in last_turn.tool_actions:
                if isinstance(act, dict) and act.get("action") == ActionType.COACHING_MODE.value and act.get("payload"):
                    active_coaching_payload = act.get("payload")
                    break

    query_lower = payload.message.lower()
    tool_actions: List[ToolAction] = []
    status_summary = None

    # Intent routing:
    # 1. Spoken Numeric Vital Readings Extraction
    iop_match_1 = re.search(
        r"(?:right|od)\s*(?:eye)?\s*(?:is|reads|measures|:)?\s*([0-9]+(?:\.[0-9]+)?)"
        r".*?(?:left|os)\s*(?:eye)?\s*(?:is|reads|measures|:)?\s*([0-9]+(?:\.[0-9]+)?)",
        payload.message,
        re.IGNORECASE,
    )
    iop_match_2 = re.search(
        r"(?:left|os)\s*(?:eye)?\s*(?:is|reads|measures|:)?\s*([0-9]+(?:\.[0-9]+)?)"
        r".*?(?:right|od)\s*(?:eye)?\s*(?:is|reads|measures|:)?\s*([0-9]+(?:\.[0-9]+)?)",
        payload.message,
        re.IGNORECASE,
    )
    bp_match = re.search(
        r"(?:bp|blood pressure)?\s*(?:is|reads|measures|:)?\s*([0-9]{2,3})\s*(?:over|\/)\s*([0-9]{2,3})",
        payload.message,
        re.IGNORECASE,
    )
    spo2_match = re.search(
        r"(?:spo2|oxygen|saturation|pulse ox)\s*(?:is|reads|measures|at|:)?\s*([0-9]{2,3}(?:\.[0-9]+)?)\s*(?:percent|%)?",
        payload.message,
        re.IGNORECASE,
    )
    if not spo2_match and ("%" in payload.message or "percent" in payload.message):
        spo2_match = re.search(
            r"([0-9]{2,3}(?:\.[0-9]+)?)\s*(?:percent|%)\s*(?:spo2|oxygen|saturation)?",
            payload.message,
            re.IGNORECASE,
        )

    if iop_match_1 or iop_match_2:
        if iop_match_1:
            r_val = float(iop_match_1.group(1))
            l_val = float(iop_match_1.group(2))
        else:
            l_val = float(iop_match_2.group(1))
            r_val = float(iop_match_2.group(2))

        max_val = max(r_val, l_val)
        tool_actions.append(
            ToolAction(
                action=ActionType.RECORD_VITAL,
                target="",
                payload={
                    "vital_type": "tonometry_iop",
                    "data": {
                        "iop_right_eye_mmhg": r_val,
                        "iop_left_eye_mmhg": l_val,
                    },
                },
            )
        )
        if max_val > 21.0:
            reply = (
                f"Logged: Right eye {r_val:.1f} mmHg, Left eye {l_val:.1f} mmHg. "
                f"Warning: Elevated intraocular pressure detected ({max_val:.1f} mmHg > 21.0 mmHg nominal). "
                "This indicates potential Spaceflight-Associated Neuro-ocular Syndrome (SANS) progression. "
                "Recommended action: Review optical coherence tomography (OCT) imaging and alert flight surgeon."
            )
            status_summary = "CAUTION" if max_val <= 26.0 else "CRITICAL"
        else:
            reply = (
                f"Logged: Right eye {r_val:.1f} mmHg, Left eye {l_val:.1f} mmHg. "
                "Bilateral intraocular pressures are within nominal limits."
            )
            status_summary = "NOMINAL"

    elif spo2_match and any(k in query_lower for k in ("spo2", "oxygen", "saturation", "pulse ox", "%", "percent")):
        spo2_val = float(spo2_match.group(1))
        tool_actions.append(
            ToolAction(
                action=ActionType.RECORD_VITAL,
                target="",
                payload={
                    "vital_type": "pulse_oximetry_spo2",
                    "data": {
                        "spo2_percentage": spo2_val,
                    },
                },
            )
        )
        if spo2_val < 95.0:
            reply = (
                f"Logged: SpO2 at {spo2_val:.1f}%. Caution: Oxygen saturation is below nominal tolerance (<95.0%). "
                "Possible environmental hypoxia or hypercapnia detected. Verify cabin air loop and CO2 scrubbers."
            )
            status_summary = "CAUTION" if spo2_val >= 92.0 else "CRITICAL"
        else:
            reply = f"Logged: SpO2 at {spo2_val:.1f}%. Arterial oxygen saturation is nominal."
            status_summary = "NOMINAL"

    elif bp_match and (int(bp_match.group(1)) >= 70 and int(bp_match.group(2)) >= 40) and not any(k in query_lower for k in ("cleared", "spacewalk", "eva")):
        sys_val = int(bp_match.group(1))
        dia_val = int(bp_match.group(2))
        tool_actions.append(
            ToolAction(
                action=ActionType.RECORD_VITAL,
                target="",
                payload={
                    "vital_type": "blood_pressure",
                    "data": {
                        "systolic_bp": sys_val,
                        "diastolic_bp": dia_val,
                    },
                },
            )
        )
        reply = f"Logged: Blood pressure {sys_val}/{dia_val} mmHg. Recorded to daily assessment draft."
        status_summary = "NOMINAL"

    # 2. Multi-Turn Coaching Step Progression
    elif (active_coaching_payload and any(k in query_lower.split() for k in ("next", "ready", "done", "continue", "proceed", "finished", "ok"))) or (active_coaching_payload and any(k in query_lower for k in ("next step", "step done"))):
        vtype = active_coaching_payload.get("vital_type", "tonometry_iop")
        curr_step = active_coaching_payload.get("step_number", 1)
        guidance = get_guidance_for_vital(vtype)
        if guidance and curr_step < len(guidance.steps):
            next_step = guidance.steps[curr_step]
            reply = (
                f"Step {next_step.step_number} of {len(guidance.steps)}: {next_step.title}. "
                f"{next_step.instruction} Microgravity technique: {next_step.microgravity_technique}."
            )
            if next_step.timed_seconds:
                reply += f" Starting {next_step.timed_seconds}-second timer."
            reply += " Say 'ready' or 'next' when complete."
            status_summary = "IN_PROGRESS"
            tool_actions.append(
                ToolAction(
                    action=ActionType.COACHING_MODE,
                    target="",
                    payload={
                        "vital_type": guidance.vital_type,
                        "step_number": next_step.step_number,
                        "total_steps": len(guidance.steps),
                        "step_title": next_step.title,
                        "timed_seconds": next_step.timed_seconds,
                        "equipment_needed": next_step.equipment_needed,
                    },
                )
            )
        else:
            title = guidance.display_title if guidance else "measurement"
            reply = (
                f"{callsign}, measurement protocol for {title} is complete. "
                "Please read out your measured values to record them (e.g., 'Right eye 23.4, Left eye 22.8')."
            )
            status_summary = "COMPLETED"

    elif active_coaching_payload and any(k in query_lower for k in ("repeat", "say again", "what was that", "repeat step")):
        vtype = active_coaching_payload.get("vital_type", "tonometry_iop")
        curr_step = active_coaching_payload.get("step_number", 1)
        guidance = get_guidance_for_vital(vtype)
        if guidance and 1 <= curr_step <= len(guidance.steps):
            step_obj = guidance.steps[curr_step - 1]
            reply = (
                f"Repeating Step {step_obj.step_number} of {len(guidance.steps)}: {step_obj.title}. "
                f"{step_obj.instruction} Microgravity technique: {step_obj.microgravity_technique}."
            )
            if step_obj.timed_seconds:
                reply += f" Countdown: {step_obj.timed_seconds} seconds."
            reply += " Say 'ready' or 'next' when finished."
            status_summary = "IN_PROGRESS"
            tool_actions.append(
                ToolAction(
                    action=ActionType.COACHING_MODE,
                    target="",
                    payload={
                        "vital_type": guidance.vital_type,
                        "step_number": step_obj.step_number,
                        "total_steps": len(guidance.steps),
                        "step_title": step_obj.title,
                        "timed_seconds": step_obj.timed_seconds,
                        "equipment_needed": step_obj.equipment_needed,
                    },
                )
            )
        else:
            reply = f"{callsign}, active coaching session could not be repeated. Say 'start guidance' to begin."
            status_summary = "STANDBY"

    # 3. Vital Coaching Intent Trigger
    elif any(k in query_lower for k in ("guide me", "how do i measure", "walk me through", "start iop", "measure iop", "start tonometry", "vital coach", "vital guidance", "start orthostatic", "guide iop", "measure tonometry")):
        if any(k in query_lower for k in ("iop", "tonometry", "ocular", "eye")):
            vital_key = "tonometry_iop"
        elif any(k in query_lower for k in ("spo2", "pulse ox", "oxygen")):
            vital_key = "pulse_oximetry_spo2"
        elif any(k in query_lower for k in ("orthostatic", "stand test", "pots")):
            vital_key = "orthostatic_stand_test"
        elif any(k in query_lower for k in ("joint", "ultrasound", "pocus", "rom")):
            vital_key = "joint_ultrasound_rom"
        elif any(k in query_lower for k in ("blood pressure", "bp")):
            vital_key = "blood_pressure"
        elif any(k in query_lower for k in ("glucose", "blood sugar")):
            vital_key = "blood_glucose"
        elif any(k in query_lower for k in ("temp", "temperature")):
            vital_key = "body_temperature"
        elif any(k in query_lower for k in ("heart rate", "pulse")):
            vital_key = "heart_rate"
        else:
            vital_key = "tonometry_iop"

        guidance = get_guidance_for_vital(vital_key)
        if guidance:
            step1 = guidance.steps[0]
            reply = (
                f"{callsign}, starting clinical vital guidance for {guidance.display_title}. "
                f"Step 1 of {len(guidance.steps)}: {step1.title}. {step1.instruction} "
                f"Microgravity technique: {step1.microgravity_technique}. Say 'ready' or 'next' when finished to proceed."
            )
            status_summary = "IN_PROGRESS"
            tool_actions.append(
                ToolAction(
                    action=ActionType.COACHING_MODE,
                    target="",
                    payload={
                        "vital_type": guidance.vital_type,
                        "step_number": 1,
                        "total_steps": len(guidance.steps),
                        "step_title": step1.title,
                        "timed_seconds": step1.timed_seconds,
                        "equipment_needed": step1.equipment_needed,
                    },
                )
            )
        else:
            reply = f"{callsign}, guidance for requested vital '{vital_key}' is not available."
            status_summary = "STANDBY"

    # 4. Proactive SANS / Hypercapnia / Symptom Detection
    elif any(k in query_lower for k in ("blurry", "blurred vision", "vision blur", "blurry vision", "blurry sight")) or ("vision" in query_lower and "blurry" in query_lower) or ("head fullness" in query_lower) or ("cephalic" in query_lower and "fullness" in query_lower):
        reply = (
            f"{callsign}, visual blurriness paired with cephalic pressure is a hallmark indicator "
            "of Spaceflight Associated Neuro-ocular Syndrome (SANS). I have activated the Ocular Pressure "
            "protocol. Say 'start iop guidance' when ready to begin rebound tonometry."
        )
        status_summary = "CAUTION"
        tool_actions.append(
            ToolAction(
                action=ActionType.NAVIGATE,
                target="/assessments/daily?protocol=ocular",
            )
        )

    elif any(k in query_lower for k in ("shortness of breath", "short of breath", "air hunger", "air feels heavy", "heavy air")):
        reply = (
            f"{callsign}, respiratory discomfort or sensation of heavy air may indicate cabin CO2 elevation (hypercapnia) "
            "or hypoxia. I have activated the Respiratory protocol. Please check your SpO2 saturation immediately."
        )
        status_summary = "CAUTION"
        tool_actions.append(
            ToolAction(
                action=ActionType.NAVIGATE,
                target="/assessments/daily?protocol=respiratory",
            )
        )

    # 5. Intent routing:
    # A. EVA clearance
    elif any(k in query_lower for k in ("eva", "spacewalk", "airlock", "suit", "cleared")):
        if latest_eva:
            status_summary = latest_eva.status
            if latest_eva.status == "READY":
                reply = (
                    f"{role} {callsign}, your pre-EVA vitals are nominal (Score: {latest_eva.score:.1f}/100). "
                    "You are currently CLEARED for extravehicular activity. Maintain suit hydration protocols."
                )
            elif latest_eva.status == "CAUTION":
                factors = ", ".join(latest_eva.limiting_factors or ["sub-optimal sleep or vitals"])
                reply = (
                    f"{callsign}, your latest EVA assessment status is CAUTION (Score: {latest_eva.score:.1f}/100). "
                    f"Limiting factors: {factors}. An updated assessment and flight surgeon review are recommended."
                )
                tool_actions.append(ToolAction(action=ActionType.NAVIGATE, target="/assessments/eva"))
            else:
                factors = ", ".join(latest_eva.limiting_factors or ["critical contraindications"])
                reply = (
                    f"Negative, {callsign}. You are NOT CLEARED for EVA (Status: NOT_READY). "
                    f"Contraindications detected: {factors}. Airlock depressurization is held."
                )
                tool_actions.append(ToolAction(action=ActionType.NAVIGATE, target="/assessments/eva"))
        else:
            status_summary = "NOT_READY"
            reply = (
                f"{callsign}, you do not have an active EVA readiness assessment logged for mission {mission_name}. "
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
                f"{callsign}, your latest Daily Health assessment shows status {latest_daily.status} "
                f"with heart rate {hr} bpm and blood pressure {sys_bp}/{dia_bp} mmHg. "
                f"Composite wellness score: {latest_daily.score:.1f}/100."
            )
        else:
            status_summary = "OVERDUE"
            reply = (
                f"{callsign}, your daily vitals have not been logged today. "
                "Please take a moment to record your resting vitals and mood score."
            )
            tool_actions.append(ToolAction(action=ActionType.NAVIGATE, target="/assessments/daily"))

    # C. Fatigue & Sleep
    elif any(k in query_lower for k in ("fatigue", "sleep", "tired", "exhausted", "circadian", "reaction time")):
        if latest_fatigue:
            status_summary = latest_fatigue.status
            reply = (
                f"{callsign}, your fatigue score is {latest_fatigue.score:.1f}/100 (Status: {latest_fatigue.status}). "
                + (f"Limiting factors: {', '.join(latest_fatigue.limiting_factors)}. " if latest_fatigue.limiting_factors else "Cognitive alertness is within operational tolerance. ")
                + "Ensure you adhere to the habitat's circadian sleep cycle."
            )
        else:
            status_summary = "PENDING"
            reply = (
                f"{callsign}, no fatigue check is on file. Please complete your sleep debt and reaction time check."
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
            reply = f"No active health alerts for {callsign}. All physiological monitoring parameters are currently nominal."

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
            f"Greetings {role} {callsign}. I am your Mission Health AI Assistant for {mission_name}. "
            "I can assist with EVA clearance checks, daily vital telemetry, fatigue screening, and NASA HRP hazard mitigations. "
            "How can I assist your health protocol today?"
        )

    now = datetime.now(timezone.utc)

    # Persist dialogue turns only when valid foreign keys exist
    if member and mission:
        user_turn = AssistantTurn(
            mission_id=mission.id,
            crew_member_id=member.id,
            role=DialogueRole.USER.value,
            transcript=payload.message,
            tool_actions=[],
        )
        db.add(user_turn)

        actions_dict = [a.model_dump(mode="json") for a in tool_actions]
        assistant_turn = AssistantTurn(
            mission_id=mission.id,
            crew_member_id=member.id,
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

