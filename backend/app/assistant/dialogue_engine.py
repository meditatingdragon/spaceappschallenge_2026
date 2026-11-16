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
from app.models.telemetry import SleepEpochSummary
from app.schemas.assistant import (
    ActionType,
    AssistantChatRequest,
    AssistantChatResponse,
    BatchRecordEVAVitalsPayload,
    BatchRecordFatigueVitalsPayload,
    BatchRecordVitalsPayload,
    DialogueRole,
    ToolAction,
)
from app.assistant.knowledge_base import lookup_hazard_guidance
from app.assistant.vital_extractor import (
    count_extracted_metrics,
    extract_eva_vitals_from_natural_language,
    extract_fatigue_vitals_from_natural_language,
    extract_vitals_from_natural_language,
    format_verbal_eva_summary,
    format_verbal_fatigue_summary,
    format_verbal_vitals_summary,
    has_eva_vitals,
    has_fatigue_vitals,
    has_numeric_vitals,
    is_checkup_initiation,
    is_eva_checkup_initiation,
    is_eva_submission_intent,
    is_fatigue_checkup_initiation,
    is_fatigue_submission_intent,
    is_submission_intent,
)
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

        epoch_res = await db.execute(
            select(SleepEpochSummary)
            .where(SleepEpochSummary.crew_member_id == member.id)
            .order_by(SleepEpochSummary.sleep_window_end_met.desc())
            .limit(1)
        )
        latest_epoch = epoch_res.scalars().first()
    else:
        latest_epoch = None

    latest_eva = next((a for a in assessments if a.assessment_type == "EVA"), None)
    latest_daily = next((a for a in assessments if a.assessment_type == "DAILY"), None)
    latest_fatigue = next((a for a in assessments if a.assessment_type == "FATIGUE"), None)

    # Fetch recent turns for coaching session and checkup flow detection
    active_coaching_payload = None
    active_checkup_step = None
    active_eva_checkup_step = None
    active_fatigue_checkup_step = None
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
                if isinstance(act, dict):
                    if act.get("action") == ActionType.COACHING_MODE.value and act.get("payload"):
                        active_coaching_payload = act.get("payload")
                        break
                    if act.get("payload") and isinstance(act.get("payload"), dict):
                        if "checkup_step" in act["payload"]:
                            active_checkup_step = act["payload"]["checkup_step"]
                            break
                        if "eva_checkup_step" in act["payload"]:
                            active_eva_checkup_step = act["payload"]["eva_checkup_step"]
                            break
                        if "fatigue_checkup_step" in act["payload"]:
                            active_fatigue_checkup_step = act["payload"]["fatigue_checkup_step"]
                            break
        if not active_checkup_step and last_turn and last_turn.transcript:
            if "Step 1: Circadian & Mood" in last_turn.transcript:
                active_checkup_step = 1
            elif "Step 2: Resting Telemetry" in last_turn.transcript:
                active_checkup_step = 2
            elif "Step 3: Spaceflight Symptoms" in last_turn.transcript:
                active_checkup_step = 3
        if not active_eva_checkup_step and last_turn and last_turn.transcript:
            if "Step 1: Sleep Rest" in last_turn.transcript:
                active_eva_checkup_step = 1
            elif "Step 2: Cardiovascular & Dosimeter" in last_turn.transcript:
                active_eva_checkup_step = 2
            elif "Step 3: Hyperbaric & Joint Screening" in last_turn.transcript:
                active_eva_checkup_step = 3
        if not active_fatigue_checkup_step and last_turn and last_turn.transcript:
            if "Step 1: Sleep Duration & Restfulness" in last_turn.transcript:
                active_fatigue_checkup_step = 1
            elif "Step 2: Subjective Fatigue & Workload" in last_turn.transcript:
                active_fatigue_checkup_step = 2
            elif "Step 3: Psychomotor Reaction Latency" in last_turn.transcript:
                active_fatigue_checkup_step = 3

    query_lower = payload.message.lower()
    tool_actions: List[ToolAction] = []
    status_summary = None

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

    # Intent routing:
    # 0a. EVA Submission Intent Check
    if is_eva_submission_intent(query_lower):
        tool_actions.append(
            ToolAction(
                action=ActionType.SUBMIT_EVA_ASSESSMENT,
                target="/assessments/eva",
                payload={"trigger": "voice_submission"},
            )
        )
        reply = f"{callsign}, evaluating pre-breathe telemetry and submitting EVA readiness assessment now."
        status_summary = "SUBMITTING_EVA"

    # 0b. Fatigue Submission Intent Check
    elif is_fatigue_submission_intent(query_lower):
        tool_actions.append(
            ToolAction(
                action=ActionType.SUBMIT_FATIGUE_ASSESSMENT,
                target="/assessments/fatigue",
                payload={"trigger": "voice_submission"},
            )
        )
        reply = f"{callsign}, calculating cognitive alertness metrics and submitting fatigue assessment now."
        status_summary = "SUBMITTING_FATIGUE"

    # 0c. Daily Submission Intent Check
    elif is_submission_intent(query_lower):
        tool_actions.append(
            ToolAction(
                action=ActionType.SUBMIT_ASSESSMENT,
                target="/assessments/daily",
                payload={"trigger": "voice_submission"},
            )
        )
        reply = f"{callsign}, evaluating telemetry and submitting daily health assessment now."
        status_summary = "SUBMITTING"

    # 1a. Guided EVA Checkup Interview Protocol
    elif is_eva_checkup_initiation(query_lower):
        reply = (
            f"Starting your EVA pre-breathe readiness checkup, {callsign}. "
            "Step 1: Sleep Rest. How many hours did you sleep in the last 24 hours, "
            "and what is your cumulative sleep over the past 48 hours?"
        )
        status_summary = "EVA_CHECKUP_STEP_1"
        tool_actions.append(
            ToolAction(
                action=ActionType.NAVIGATE,
                target="/assessments/eva",
                payload={"eva_checkup_step": 1},
            )
        )

    # 1b. Guided Fatigue Checkup Interview Protocol
    elif is_fatigue_checkup_initiation(query_lower):
        reply = (
            f"Starting your fatigue and cognitive alertness checkup, {callsign}. "
            "Step 1: Sleep Duration & Restfulness. How many hours did you sleep during your last rest cycle, "
            "and how would you rate your sleep quality from 1 to 10?"
        )
        status_summary = "FATIGUE_CHECKUP_STEP_1"
        tool_actions.append(
            ToolAction(
                action=ActionType.NAVIGATE,
                target="/assessments/fatigue",
                payload={"fatigue_checkup_step": 1},
            )
        )

    # 1c. Guided Daily Checkup Interview Protocol
    elif is_checkup_initiation(query_lower):
        reply = (
            f"Starting your daily health checkup, {callsign}. "
            "Step 1: Circadian & Mood. How many hours of sleep did you get during your rest cycle, "
            "and how would you rate your mood and alertness on a scale of 1 to 10?"
        )
        status_summary = "CHECKUP_STEP_1"
        tool_actions.append(
            ToolAction(
                action=ActionType.NAVIGATE,
                target="/assessments/daily",
                payload={"checkup_step": 1},
            )
        )

    # 2a. EVA Checkup Multi-Turn State Machine
    elif active_eva_checkup_step == 1:
        extracted = extract_eva_vitals_from_natural_language(payload.message)
        sleep_warning = ""
        if extracted and has_eva_vitals(extracted):
            tool_actions.append(
                ToolAction(
                    action=ActionType.BATCH_RECORD_EVA_VITALS,
                    target="/assessments/eva",
                    payload=extracted.model_dump(),
                )
            )
            if extracted.sleep_last_24h is not None and extracted.sleep_last_24h < 6.5:
                sleep_warning = f" Caution: {extracted.sleep_last_24h:g} hours is below the 6.5-hour pre-EVA operational cutoff."
            v_summary = format_verbal_eva_summary(extracted, callsign)
            reply = (
                f"{v_summary}{sleep_warning} "
                "Step 2: Cardiovascular & Dosimeter. Please provide your resting pulse, "
                "blood pressure, and suit dosimeter radiation reading."
            )
        else:
            reply = (
                "Step 2: Cardiovascular & Dosimeter. Please provide your resting pulse, "
                "blood pressure, and suit dosimeter radiation reading."
            )
        status_summary = "EVA_CHECKUP_STEP_2"
        tool_actions.append(
            ToolAction(
                action=ActionType.NAVIGATE,
                target="/assessments/eva",
                payload={"eva_checkup_step": 2},
            )
        )

    elif active_eva_checkup_step == 2:
        extracted = extract_eva_vitals_from_natural_language(payload.message)
        if extracted and has_eva_vitals(extracted):
            tool_actions.append(
                ToolAction(
                    action=ActionType.BATCH_RECORD_EVA_VITALS,
                    target="/assessments/eva",
                    payload=extracted.model_dump(),
                )
            )
            v_summary = format_verbal_eva_summary(extracted, callsign)
            reply = (
                f"{v_summary} "
                "Step 3: Hyperbaric & Joint Screening. Are you experiencing any ear fullness, "
                "sinus block, or joint discomfort?"
            )
        else:
            reply = (
                "Step 3: Hyperbaric & Joint Screening. Are you experiencing any ear fullness, "
                "sinus block, or joint discomfort?"
            )
        status_summary = "EVA_CHECKUP_STEP_3"
        tool_actions.append(
            ToolAction(
                action=ActionType.NAVIGATE,
                target="/assessments/eva",
                payload={"eva_checkup_step": 3},
            )
        )

    elif active_eva_checkup_step == 3:
        extracted = extract_eva_vitals_from_natural_language(payload.message)
        screening_notes = []
        if extracted and has_eva_vitals(extracted):
            tool_actions.append(
                ToolAction(
                    action=ActionType.BATCH_RECORD_EVA_VITALS,
                    target="/assessments/eva",
                    payload=extracted.model_dump(),
                )
            )
            if extracted.ear_fullness_sinus_block:
                screening_notes.append("Barotrauma risk indicated (ear fullness/sinus block)")
            elif extracted.ear_fullness_sinus_block is False:
                screening_notes.append("Sinus equalization nominal")
            if extracted.joint_musculoskeletal_pain:
                loc = f" ({extracted.joint_location})" if extracted.joint_location else ""
                screening_notes.append(f"Joint discomfort reported{loc}")
            elif extracted.joint_musculoskeletal_pain is False:
                screening_notes.append("Joints nominal without pain")

        note_str = f"Screening: {'; '.join(screening_notes)}. " if screening_notes else ""
        reply = (
            f"{note_str}Pre-breathe screening protocol complete. All EVA readiness telemetry has been recorded. "
            "Preliminary clearance prognosis: nominal. Review your assessment draft on screen, "
            "and say 'evaluate EVA clearance' when ready to finalize."
        )
        status_summary = "READY_TO_SUBMIT_EVA"
        tool_actions.append(
            ToolAction(
                action=ActionType.NAVIGATE,
                target="/assessments/eva",
                payload={"eva_checkup_step": 4},
            )
        )

    # 2b. Fatigue Checkup Multi-Turn State Machine
    elif active_fatigue_checkup_step == 1:
        extracted = extract_fatigue_vitals_from_natural_language(payload.message)
        if extracted and has_fatigue_vitals(extracted):
            tool_actions.append(
                ToolAction(
                    action=ActionType.BATCH_RECORD_FATIGUE_VITALS,
                    target="/assessments/fatigue",
                    payload=extracted.model_dump(),
                )
            )
            v_summary = format_verbal_fatigue_summary(extracted, callsign)
            reply = (
                f"{v_summary} "
                "Step 2: Subjective Fatigue & Workload. On a scale of 1 to 10, "
                "what is your subjective fatigue and workload strain?"
            )
        else:
            reply = (
                "Step 2: Subjective Fatigue & Workload. On a scale of 1 to 10, "
                "what is your subjective fatigue and workload strain?"
            )
        status_summary = "FATIGUE_CHECKUP_STEP_2"
        tool_actions.append(
            ToolAction(
                action=ActionType.NAVIGATE,
                target="/assessments/fatigue",
                payload={"fatigue_checkup_step": 2},
            )
        )

    elif active_fatigue_checkup_step == 2:
        extracted = extract_fatigue_vitals_from_natural_language(payload.message)
        if extracted and has_fatigue_vitals(extracted):
            tool_actions.append(
                ToolAction(
                    action=ActionType.BATCH_RECORD_FATIGUE_VITALS,
                    target="/assessments/fatigue",
                    payload=extracted.model_dump(),
                )
            )
            v_summary = format_verbal_fatigue_summary(extracted, callsign)
            reply = (
                f"{v_summary} "
                "Step 3: Psychomotor Reaction Latency. Please report your reaction time in milliseconds "
                "or complete the on-screen reaction test."
            )
        else:
            reply = (
                "Step 3: Psychomotor Reaction Latency. Please report your reaction time in milliseconds "
                "or complete the on-screen reaction test."
            )
        status_summary = "FATIGUE_CHECKUP_STEP_3"
        tool_actions.append(
            ToolAction(
                action=ActionType.NAVIGATE,
                target="/assessments/fatigue",
                payload={"fatigue_checkup_step": 3},
            )
        )

    elif active_fatigue_checkup_step == 3:
        extracted = extract_fatigue_vitals_from_natural_language(payload.message)
        reaction_note = ""
        if extracted and has_fatigue_vitals(extracted):
            tool_actions.append(
                ToolAction(
                    action=ActionType.BATCH_RECORD_FATIGUE_VITALS,
                    target="/assessments/fatigue",
                    payload=extracted.model_dump(),
                )
            )
            if extracted.reaction_time_ms is not None:
                reaction_note = f"Logged reaction latency: {extracted.reaction_time_ms} ms. "

        reply = (
            f"{reaction_note}All fatigue telemetry parameters have been recorded. "
            "Sleep debt and alertness baseline updated. Preliminary readiness prognosis: nominal. "
            "Say 'calculate fatigue index' to finalize and evaluate readiness score."
        )
        status_summary = "READY_TO_SUBMIT_FATIGUE"
        tool_actions.append(
            ToolAction(
                action=ActionType.NAVIGATE,
                target="/assessments/fatigue",
                payload={"fatigue_checkup_step": 4},
            )
        )

    # 2c. Daily Health Checkup Multi-Turn State Machine
    elif active_checkup_step == 1:
        extracted = extract_vitals_from_natural_language(payload.message)
        if extracted:
            tool_actions.append(
                ToolAction(
                    action=ActionType.BATCH_RECORD_VITALS,
                    target="/assessments/daily",
                    payload=extracted.model_dump(),
                )
            )
            v_summary = format_verbal_vitals_summary(extracted, callsign).replace(" Recorded to daily assessment draft.", "")
            reply = (
                f"{v_summary}. "
                "Step 2: Resting Telemetry. Please provide your resting pulse, blood pressure, "
                "core temperature, and blood glucose."
            )
        else:
            reply = (
                "Step 2: Resting Telemetry. Please provide your resting pulse, blood pressure, "
                "core temperature, and blood glucose."
            )
        status_summary = "CHECKUP_STEP_2"
        tool_actions.append(
            ToolAction(
                action=ActionType.NAVIGATE,
                target="/assessments/daily",
                payload={"checkup_step": 2},
            )
        )

    elif active_checkup_step == 2:
        extracted = extract_vitals_from_natural_language(payload.message)
        if extracted:
            tool_actions.append(
                ToolAction(
                    action=ActionType.BATCH_RECORD_VITALS,
                    target="/assessments/daily",
                    payload=extracted.model_dump(),
                )
            )
            v_summary = format_verbal_vitals_summary(extracted, callsign).replace(" Recorded to daily assessment draft.", "")
            reply = (
                f"{v_summary}. "
                "Step 3: Spaceflight Symptoms. Are you experiencing any vision changes, headaches, "
                "nausea, nasal congestion, or vestibular symptoms today?"
            )
        else:
            reply = (
                "Step 3: Spaceflight Symptoms. Are you experiencing any vision changes, headaches, "
                "nausea, nasal congestion, or vestibular symptoms today?"
            )
        status_summary = "CHECKUP_STEP_3"
        tool_actions.append(
            ToolAction(
                action=ActionType.NAVIGATE,
                target="/assessments/daily",
                payload={"checkup_step": 3},
            )
        )

    elif active_checkup_step == 3:
        extracted = extract_vitals_from_natural_language(payload.message)
        if extracted and extracted.symptoms:
            tool_actions.append(
                ToolAction(
                    action=ActionType.BATCH_RECORD_VITALS,
                    target="/assessments/daily",
                    payload=extracted.model_dump(),
                )
            )
            symptom_note = f"Logged symptoms: {', '.join(extracted.symptoms)}."
        else:
            symptom_note = "No adverse symptoms reported."
        reply = (
            f"{symptom_note} All daily health telemetry parameters have been recorded. "
            "Review your assessment draft on screen. Say 'submit assessment' when ready to finalize."
        )
        status_summary = "READY_TO_SUBMIT"
        tool_actions.append(
            ToolAction(
                action=ActionType.NAVIGATE,
                target="/assessments/daily",
                payload={"checkup_step": 4},
            )
        )

    elif iop_match_1 or iop_match_2:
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

    elif (
        (eva_vitals := extract_eva_vitals_from_natural_language(payload.message)) is not None
        and has_eva_vitals(eva_vitals)
        and (
            any(k in query_lower for k in ("eva", "pre-eva", "pre-breathe", "spacewalk", "airlock", "dosimeter", "ear fullness", "sinus block", "range of motion", "rom", "joint pain", "barotrauma"))
            or eva_vitals.recent_radiation_msv is not None
            or eva_vitals.sleep_last_48h is not None
            or eva_vitals.ear_fullness_sinus_block is not None
            or eva_vitals.joint_musculoskeletal_pain is not None
            or eva_vitals.range_of_motion_percent is not None
            or eva_vitals.pocus_effusion_detected is not None
        )
    ):
        tool_actions.append(
            ToolAction(
                action=ActionType.BATCH_RECORD_EVA_VITALS,
                target="/assessments/eva",
                payload=eva_vitals.model_dump(),
            )
        )
        reply = format_verbal_eva_summary(eva_vitals, callsign)
        status_summary = "NOMINAL"

    elif (
        (fatigue_vitals := extract_fatigue_vitals_from_natural_language(payload.message)) is not None
        and has_fatigue_vitals(fatigue_vitals)
        and (
            any(k in query_lower for k in ("fatigue", "reaction time", "latency", "reaction speed", "sleep quality", "workload", "strain", "tiredness", "exhaustion", "rest cycle", "alertness"))
            or fatigue_vitals.reaction_time_ms is not None
            or fatigue_vitals.sleep_quality_rating is not None
            or fatigue_vitals.subjective_fatigue is not None
        )
    ):
        tool_actions.append(
            ToolAction(
                action=ActionType.BATCH_RECORD_FATIGUE_VITALS,
                target="/assessments/fatigue",
                payload=fatigue_vitals.model_dump(),
            )
        )
        reply = format_verbal_fatigue_summary(fatigue_vitals, callsign)
        status_summary = "NOMINAL"

    elif (compound_vitals := extract_vitals_from_natural_language(payload.message)) is not None and has_numeric_vitals(compound_vitals):
        num_metrics = count_extracted_metrics(compound_vitals)
        if (
            num_metrics == 1
            and compound_vitals.systolic_bp is not None
            and "cuff" in query_lower
            and not any(k in query_lower for k in ("cleared", "spacewalk", "eva"))
        ):
            tool_actions.append(
                ToolAction(
                    action=ActionType.RECORD_VITAL,
                    target="",
                    payload={
                        "vital_type": "blood_pressure",
                        "data": {
                            "systolic_bp": compound_vitals.systolic_bp,
                            "diastolic_bp": compound_vitals.diastolic_bp,
                        },
                    },
                )
            )
            reply = f"Logged: Blood pressure {compound_vitals.systolic_bp}/{compound_vitals.diastolic_bp} mmHg. Recorded to daily assessment draft."
            status_summary = "NOMINAL"
        elif num_metrics > 0 and not any(k in query_lower for k in ("cleared", "spacewalk", "eva")):
            tool_actions.append(
                ToolAction(
                    action=ActionType.BATCH_RECORD_VITALS,
                    target="/assessments/daily",
                    payload=compound_vitals.model_dump(),
                )
            )
            reply = format_verbal_vitals_summary(compound_vitals, callsign)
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
    # A0. Why EVA locked / restricted inquiry
    elif re.search(r"(why.*(caution|not ready|locked|fail|eva|hold))", query_lower) or (
        "why" in query_lower and any(w in query_lower for w in ("not ready", "locked", "caution", "disqualified"))
    ):
        sleep_h = None
        if latest_epoch:
            sleep_h = latest_epoch.total_sleep_hours
        elif latest_eva and latest_eva.metrics:
            sleep_h = latest_eva.metrics.get("sleep_last_24h")

        if sleep_h is not None and float(sleep_h) < 6.0:
            reply = (
                f"Your EVA status is restricted due to objective wearable actigraphy: cumulative sleep was only {float(sleep_h):.1f} hours over the past cycle."
            )
        elif latest_eva and (latest_eva.limiting_factors or latest_eva.status != "READY"):
            factors = ", ".join(latest_eva.limiting_factors or ["objective physiological thresholds"])
            reply = f"Your EVA status is restricted ({latest_eva.status}). Limiting factors: {factors}."
        else:
            reply = f"{callsign}, your EVA clearance is currently nominal."
        status_summary = latest_eva.status if latest_eva else "NOT_READY"
        tool_actions.append(ToolAction(action=ActionType.NAVIGATE, target="/assessments/eva"))

    # A1. Wearable Actigraphy & Sleep Metrics
    elif re.search(r"(actigraphy|wearable|sleep metric|sleep efficiency|micro arousal|sleep debt)", query_lower):
        if latest_epoch:
            fatigue_val = f"{latest_fatigue.score:.1f}" if latest_fatigue else "85.0"
            reply = (
                f"Commander {callsign}, your latest wearable sleep summary indicates {latest_epoch.total_sleep_hours:.1f} hours of sleep "
                f"with {latest_epoch.efficiency_percentage:.1f}% efficiency and {latest_epoch.total_micro_arousals} micro-arousals. "
                f"Your composite fatigue score is {fatigue_val}/100."
            )
            status_summary = "READY" if latest_epoch.total_sleep_hours >= 6.0 else "CAUTION"
        else:
            reply = (
                f"Commander {callsign}, no wearable sleep summary has been recorded yet for your profile. "
                "Please sync your ARCHeR actigraphy sensor."
            )
            status_summary = "PENDING"
        tool_actions.append(ToolAction(action=ActionType.NAVIGATE, target="/assessments/fatigue"))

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
            f"Greetings {role} {callsign}. I am A.S.T.R.A. (Autonomous Spaceflight Telehealth & Readiness Assistant) for {mission_name}. "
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

