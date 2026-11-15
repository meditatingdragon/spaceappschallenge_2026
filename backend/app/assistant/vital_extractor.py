from __future__ import annotations
import re
from typing import List, Optional
from pydantic import ValidationError
from app.schemas.assistant import (
    BatchRecordEVAVitalsPayload,
    BatchRecordFatigueVitalsPayload,
    BatchRecordVitalsPayload,
)

# Regex Patterns for Multi-Entity Vital Slot Filling
# Heart Rate: 30-220 bpm
HR_PATTERNS = [
    re.compile(r"(?:resting\s+)?(?:pulse|heart rate|hr)(?:\s*(?:is|reads|measures|at|:))?\s*(\b[3-9]\d|1\d\d|2[0-2]\d)\b", re.IGNORECASE),
    re.compile(r"\b(\b[3-9]\d|1\d\d|2[0-2]\d)\s*(?:bpm)\b", re.IGNORECASE),
]

# Blood Pressure: Systolic 70-240, Diastolic 40-140
BP_PATTERNS = [
    re.compile(r"(?:bp|blood pressure|cuff|pressure)?\s*(?:is|reads|measures|at|:)?\s*(\b[7-9]\d|1\d\d|2[0-4]\d)\s*(?:over|\/)\s*(\b[4-9]\d|1[0-4]\d)\b", re.IGNORECASE),
]

# Body Temperature: 35.0 - 42.0 C
TEMP_PATTERNS = [
    re.compile(r"(?:core\s+)?(?:temp|temperature)(?:\s*(?:is|reads|measures|at|:))?\s*(\b3[5-9](?:\.[0-9]+)?|4[0-2](?:\.[0-9]+)?)\b", re.IGNORECASE),
    re.compile(r"\b(3[5-9]\.[0-9]+|4[0-2]\.[0-9]+)\s*(?:°?c|degrees|celsius)\b", re.IGNORECASE),
]

# Blood Glucose: 40 - 350 mg/dL
GLUCOSE_PATTERNS = [
    re.compile(r"(?:blood\s+)?(?:glucose|sugar)(?:\s*(?:is|reads|measures|at|level|:))?\s*(\b[4-9]\d|[1-3]\d\d)\b", re.IGNORECASE),
    re.compile(r"\b([4-9]\d|[1-3]\d\d)\s*(?:mg\/dl|mg\/dL)\b", re.IGNORECASE),
]

# Sleep Hours: 0.0 - 24.0 hours
SLEEP_PATTERNS = [
    re.compile(r"(?:slept|sleep)(?:\s*(?:for|duration|was|is|:))?\s*(\b\d+(?:\.\d+)?)\s*(?:hours|hrs|h)?\b", re.IGNORECASE),
]

# Mood Score: 1 - 10
MOOD_PATTERNS = [
    re.compile(r"(?:mood|morale|stress score)(?:\s*score)?(?:\s*(?:is|reads|level|at|:))?\s*(\b[1-9]|10)\b(?:\s*(?:\/|\s*out of\s*)10)?", re.IGNORECASE),
]

# Known symptoms to track
KNOWN_SYMPTOMS = [
    "headache",
    "nausea",
    "motion sickness",
    "blurred vision",
    "blurry vision",
    "head fullness",
    "cephalic fullness",
    "nasal congestion",
    "vestibular discomfort",
    "dizziness",
    "fatigue",
    "back pain",
    "insomnia",
    "eye strain",
    "cough",
]

SUBMISSION_PATTERN = re.compile(
    r"\b(submit|finalize)\s+(?:daily\s+)?(?:health\s+)?(?:assessment|checkup|form)\b",
    re.IGNORECASE,
)

CHECKUP_INITIATION_PATTERN = re.compile(
    r"\b(start|begin|run|conduct)\s+(?:daily\s+)?(?:health\s+)?checkup\b",
    re.IGNORECASE,
)


def extract_vitals_from_natural_language(text: str) -> Optional[BatchRecordVitalsPayload]:
    """
    Parses natural language spoken transcripts to extract structured vitals,
    circadian parameters, and symptoms into a BatchRecordVitalsPayload.
    """
    if not text:
        return None

    cleaned_text = text.strip()
    hr: Optional[int] = None
    sys_bp: Optional[int] = None
    dia_bp: Optional[int] = None
    temp: Optional[float] = None
    glucose: Optional[int] = None
    sleep: Optional[float] = None
    mood: Optional[int] = None
    symptoms: List[str] = []

    # 1. Blood Pressure
    for p in BP_PATTERNS:
        m = p.search(cleaned_text)
        if m:
            s_val = int(m.group(1))
            d_val = int(m.group(2))
            if 70 <= s_val <= 240 and 40 <= d_val <= 140:
                sys_bp = s_val
                dia_bp = d_val
                break

    # 2. Heart Rate
    for p in HR_PATTERNS:
        m = p.search(cleaned_text)
        if m:
            val = int(m.group(1))
            if 30 <= val <= 220:
                hr = val
                break

    # 3. Body Temperature
    for p in TEMP_PATTERNS:
        m = p.search(cleaned_text)
        if m:
            val = float(m.group(1))
            if 35.0 <= val <= 42.0:
                temp = round(val, 1)
                break

    # 4. Blood Glucose
    for p in GLUCOSE_PATTERNS:
        m = p.search(cleaned_text)
        if m:
            val = int(m.group(1))
            if 40 <= val <= 350:
                glucose = val
                break

    # 5. Sleep Hours
    for p in SLEEP_PATTERNS:
        m = p.search(cleaned_text)
        if m:
            val = float(m.group(1))
            if 0.0 <= val <= 24.0:
                sleep = round(val, 1)
                break

    # 6. Mood Score
    for p in MOOD_PATTERNS:
        m = p.search(cleaned_text)
        if m:
            val = int(m.group(1))
            if 1 <= val <= 10:
                mood = val
                break

    # 7. Symptoms Screening (with negation detection)
    lower_text = cleaned_text.lower()
    for s in KNOWN_SYMPTOMS:
        if s in lower_text:
            # Check for negation preceding the symptom, including coordinate lists like "denies headache and nausea"
            neg_pattern = rf"\b(no|not|denies|without|zero|none)\s+(?:[a-z]+\s+)*(?:and\s+|or\s+)?{re.escape(s)}\b"
            if not re.search(neg_pattern, lower_text):
                # Also ensure the sentence isn't just "no symptoms"
                if not re.search(r"\b(no|none|without|zero)\s+(?:adverse\s+)?symptoms\b", lower_text):
                    symptoms.append(s)

    # Return None if zero metrics/symptoms detected
    if (
        hr is None
        and sys_bp is None
        and dia_bp is None
        and temp is None
        and glucose is None
        and sleep is None
        and mood is None
        and not symptoms
    ):
        return None

    try:
        return BatchRecordVitalsPayload(
            heart_rate=hr,
            systolic_bp=sys_bp,
            diastolic_bp=dia_bp,
            body_temperature=temp,
            blood_glucose=glucose,
            sleep_hours=sleep,
            mood_score=mood,
            symptoms=symptoms,
        )
    except ValidationError:
        return None


# Alias for backward/spec compatibility
extract_compound_vitals = extract_vitals_from_natural_language


def count_extracted_metrics(payload: BatchRecordVitalsPayload) -> int:
    """Returns the total number of distinct telemetry fields populated."""
    count = 0
    if payload.heart_rate is not None:
        count += 1
    if payload.systolic_bp is not None and payload.diastolic_bp is not None:
        count += 1
    if payload.body_temperature is not None:
        count += 1
    if payload.blood_glucose is not None:
        count += 1
    if payload.sleep_hours is not None:
        count += 1
    if payload.mood_score is not None:
        count += 1
    if payload.symptoms:
        count += 1
    return count


def has_numeric_vitals(payload: BatchRecordVitalsPayload) -> bool:
    """Returns True if at least one quantitative vital or circadian parameter is present."""
    return any(
        v is not None
        for v in (
            payload.heart_rate,
            payload.systolic_bp,
            payload.body_temperature,
            payload.blood_glucose,
            payload.sleep_hours,
            payload.mood_score,
        )
    )


def format_verbal_vitals_summary(payload: BatchRecordVitalsPayload, callsign: str = "Astronaut") -> str:
    """
    Constructs a natural spoken verbal confirmation summary for TTS synthesis.
    """
    parts: List[str] = []
    if payload.heart_rate is not None:
        parts.append(f"resting pulse {payload.heart_rate} bpm")
    if payload.systolic_bp is not None and payload.diastolic_bp is not None:
        parts.append(f"blood pressure {payload.systolic_bp}/{payload.diastolic_bp} mmHg")
    if payload.body_temperature is not None:
        parts.append(f"core temperature {payload.body_temperature:.1f}°C")
    if payload.blood_glucose is not None:
        parts.append(f"blood glucose {payload.blood_glucose} mg/dL")
    if payload.sleep_hours is not None:
        parts.append(f"{payload.sleep_hours:g} hours of sleep")
    if payload.mood_score is not None:
        parts.append(f"mood score {payload.mood_score}/10")
    if payload.symptoms:
        parts.append(f"symptoms: {', '.join(payload.symptoms)}")

    if not parts:
        return f"{callsign}, no clinical vitals were recognized."

    if len(parts) == 1:
        items_str = parts[0]
    elif len(parts) == 2:
        items_str = f"{parts[0]} and {parts[1]}"
    else:
        items_str = f"{', '.join(parts[:-1])}, and {parts[-1]}"

    return f"Logged {items_str}. Recorded to daily assessment draft."


def is_submission_intent(text: str) -> bool:
    """Checks whether the user's message expresses intent to submit the assessment."""
    t = text.strip().lower()
    if SUBMISSION_PATTERN.search(t):
        return True
    return t in (
        "submit assessment",
        "submit daily assessment",
        "submit daily health",
        "submit form",
        "finalize assessment",
        "finalize checkup",
        "submit checkup",
        "finalize daily checkup",
        "submit daily checkup",
    )


def is_checkup_initiation(text: str) -> bool:
    """Checks whether the user's message requests to start the daily checkup interview."""
    t = text.strip().lower()
    if CHECKUP_INITIATION_PATTERN.search(t):
        return True
    return t in (
        "start daily checkup",
        "daily checkup",
        "start checkup",
        "begin daily checkup",
        "daily health checkup",
        "conduct daily checkup",
    )


# ---------------------------------------------------------------------------
# EVA Readiness Slot Filling Patterns & Functions
# ---------------------------------------------------------------------------

EVA_HR_PATTERNS = [
    re.compile(r"(?:pre[- ]?eva\s+)?(?:resting\s+)?(?:pulse|heart\s*rate|hr)(?:\s*(?:is|reads|measures|at|:))?\s*(\b[3-9]\d|1[0-7]\d|180)\b", re.IGNORECASE),
    re.compile(r"\b(\b[3-9]\d|1[0-7]\d|180)\s*(?:bpm)\b", re.IGNORECASE),
]

EVA_BP_PATTERNS = [
    re.compile(r"(?:pre[- ]?breathe\s+)?(?:bp|blood\s*pressure|cuff|pressure)?\s*(?:is|reads|measures|at|:)?\s*(\b[7-9]\d|1\d\d|2[0-2]\d)\s*(?:over|\/)\s*(\b[4-9]\d|1[0-4]\d)\b", re.IGNORECASE),
]

EVA_SLEEP_48H_PATTERNS = [
    re.compile(r"(?:cumulative\s+)?(?:sleep|slept)(?:\s*(?:(?:in|over)?(?: the)?\s*past 48\s*(?:h|hrs|hours)?|48\s*(?:h|hrs|hours)?))(?:\s*(?:was|is|for|logged|:))?\s*(\b\d+(?:\.\d+)?)\s*(?:hours|hrs|h)?\b", re.IGNORECASE),
    re.compile(r"(?:48\s*(?:h|hrs|hours)?\s*(?:cumulative\s+)?(?:sleep|slept))(?:\s*(?:was|is|for|logged|:))?\s*(\b\d+(?:\.\d+)?)\s*(?:hours|hrs|h)?\b", re.IGNORECASE),
    re.compile(r"(\b\d+(?:\.\d+)?)\s*(?:hours|hrs|h)?\s*(?:cumulative\s+)?(?:sleep|slept)?\s*(?:over|in|for|past)(?: the)?\s*past?\s*48\s*(?:h|hrs|hours)?", re.IGNORECASE),
    re.compile(r"(?:over|in|past)(?: the)?\s*past?\s*48\s*(?:h|hrs|hours)?\s*(?:cumulative\s+)?(?:sleep|slept)?(?:\s*(?:was|is|for|logged|:))?\s*(\b\d+(?:\.\d+)?)\s*(?:hours|hrs|h)?\b", re.IGNORECASE),
]

EVA_SLEEP_24H_PATTERNS = [
    re.compile(r"(?:slept|sleep)(?:\s*(?:last night|(?:in|over)?(?: the)?\s*past 24\s*(?:h|hrs|hours)?|24\s*(?:h|hrs|hours)?))(?:\s*(?:was|is|for|logged|:))?\s*(\b\d+(?:\.\d+)?)\s*(?:hours|hrs|h)?\b", re.IGNORECASE),
    re.compile(r"(?:24\s*(?:h|hrs|hours)?\s*(?:sleep|slept))(?:\s*(?:was|is|for|logged|:))?\s*(\b\d+(?:\.\d+)?)\s*(?:hours|hrs|h)?\b", re.IGNORECASE),
    re.compile(r"(\b\d+(?:\.\d+)?)\s*(?:hours|hrs|h)?\s*(?:sleep|slept)?\s*(?:in|over|for|past)(?: the)?\s*past?\s*24\s*(?:h|hrs|hours)?", re.IGNORECASE),
    re.compile(r"(?:slept|sleep)(?:\s*(?:for|duration|was|is|logged|:))?\s*(\b\d+(?:\.\d+)?)\s*(?:hours|hrs|h)?\b", re.IGNORECASE),
]

EVA_RADIATION_PATTERNS = [
    re.compile(r"(?:dosimeter|radiation)(?:\s*(?:reading|level|is|reads|at|:))?\s*(\b\d+(?:\.\d+)?)\s*(?:msv|millisieverts)?\b", re.IGNORECASE),
    re.compile(r"\b(\b\d+(?:\.\d+)?)\s*(?:msv|millisieverts)\b", re.IGNORECASE),
]

EVA_EAR_NEGATIVE_PATTERN = re.compile(
    r"\b(ears? (?:are )?clear|no sinus (?:issues|block|congestion|pressure)|equalization (?:is )?nominal|sinus(?:es)? (?:are )?clear|no ear fullness|ears equalized|cleared ears nominal(?:ly)?|ears clear)\b",
    re.IGNORECASE,
)
EVA_EAR_AFFIRMATIVE_PATTERN = re.compile(
    r"\b(ear fullness|sinus block|sinus congestion|ears blocked|trouble equalizing|difficulty clearing ears|sinus pressure|ear blockage)\b",
    re.IGNORECASE,
)

EVA_JOINT_NEGATIVE_PATTERN = re.compile(
    r"\b(no joint pain|joints (?:are )?nominal|no stiffness|no musculoskeletal pain|joints clear|no joint discomfort|no pain)\b",
    re.IGNORECASE,
)
EVA_JOINT_AFFIRMATIVE_PATTERN = re.compile(
    r"\b((?:shoulder|knee|elbow|wrist|ankle|hip|finger|back)?\s*(?:pain|stiffness|discomfort)|joint (?:pain|discomfort|stiffness)|musculoskeletal pain)\b",
    re.IGNORECASE,
)

EVA_ROM_PATTERN = re.compile(r"(?:rom|range of motion)(?:\s*(?:is|at|:))?\s*(\b[0-9]{1,3}(?:\.[0-9]+)?)\s*(?:%|percent)?\b", re.IGNORECASE)
EVA_SPO2_PATTERN = re.compile(r"(?:spo2|oxygen|saturation)(?:\s*(?:is|at|:))?\s*(\b[7-9]\d|100(?:\.0+)?)\s*(?:%|percent)?\b", re.IGNORECASE)
EVA_RESP_RATE_PATTERN = re.compile(r"(?:respiratory\s+rate|resp\s+rate|rr)(?:\s*(?:is|at|:))?\s*(\b[8-9]|[1-3]\d|40)\s*(?:bpm|breaths\/min)?\b", re.IGNORECASE)
EVA_PERFUSION_PATTERN = re.compile(r"(?:perfusion\s+index|pi)(?:\s*(?:is|at|:))?\s*(\b\d+(?:\.\d+)?)\b", re.IGNORECASE)
EVA_CIRCUMFERENCE_PATTERN = re.compile(r"(?:circumference\s+delta|circumference\s+swelling|swelling\s+delta)(?:\s*(?:is|at|:))?\s*(\b\d+(?:\.\d+)?)\s*(?:cm)?\b", re.IGNORECASE)
EVA_POCUS_AFFIRMATIVE_PATTERN = re.compile(r"\b(pocus effusion detected|effusion present|effusion detected)\b", re.IGNORECASE)
EVA_POCUS_NEGATIVE_PATTERN = re.compile(r"\b(no effusion|pocus negative|no pocus effusion)\b", re.IGNORECASE)

EVA_SUBMISSION_PATTERN = re.compile(
    r"\b(evaluate|submit|finalize)\s+(?:(?:pre[- ]?breathe|eva)\s+(?:suit\s+)?(?:readiness|clearance|assessment|form)|(?:eva\s+)?(?:clearance|readiness))\b",
    re.IGNORECASE,
)

EVA_CHECKUP_INITIATION_PATTERN = re.compile(
    r"\b(start|begin|run|conduct)\s+(?:(?:pre[- ]?breathe\s+)?(?:eva|spacewalk)|pre[- ]?breathe)\s+(?:readiness\s+)?checkup\b",
    re.IGNORECASE,
)


def extract_eva_vitals_from_natural_language(text: str) -> Optional[BatchRecordEVAVitalsPayload]:
    """
    Parses natural language spoken transcripts to extract structured pre-breathe vitals,
    radiation dosimeter readings, sleep duration, and hyperbaric/joint symptoms.
    """
    if not text:
        return None

    cleaned_text = text.strip()
    hr: Optional[int] = None
    sys_bp: Optional[int] = None
    dia_bp: Optional[int] = None
    sleep_24h: Optional[float] = None
    sleep_48h: Optional[float] = None
    radiation_msv: Optional[float] = None
    ear_fullness: Optional[bool] = None
    joint_pain: Optional[bool] = None
    joint_location: Optional[str] = None
    rom: Optional[float] = None
    circumference: Optional[float] = None
    pocus_effusion: Optional[bool] = None
    spo2: Optional[float] = None
    resp_rate: Optional[int] = None
    perfusion: Optional[float] = None

    # 1. Blood Pressure
    for p in EVA_BP_PATTERNS:
        m = p.search(cleaned_text)
        if m:
            s_val = int(m.group(1))
            d_val = int(m.group(2))
            if 70 <= s_val <= 220 and 40 <= d_val <= 140:
                sys_bp = s_val
                dia_bp = d_val
                break

    # 2. Heart Rate
    for p in EVA_HR_PATTERNS:
        m = p.search(cleaned_text)
        if m:
            val = int(m.group(1))
            if 35 <= val <= 180:
                hr = val
                break

    # 3. Cumulative Sleep Last 48h
    masked_for_24 = cleaned_text
    for p in EVA_SLEEP_48H_PATTERNS:
        m = p.search(cleaned_text)
        if m:
            val = float(m.group(1))
            if 0.0 <= val <= 48.0:
                sleep_48h = round(val, 1)
                # Mask the matched range so 24h search doesn't take 48h value
                masked_for_24 = cleaned_text[:m.start()] + " " * (m.end() - m.start()) + cleaned_text[m.end():]
                break

    # 4. Sleep Last 24h
    for p in EVA_SLEEP_24H_PATTERNS:
        m = p.search(masked_for_24)
        if m:
            val = float(m.group(1))
            if 0.0 <= val <= 24.0:
                sleep_24h = round(val, 1)
                break

    # 5. Dosimeter Radiation
    for p in EVA_RADIATION_PATTERNS:
        m = p.search(cleaned_text)
        if m:
            val = float(m.group(1))
            if 0.0 <= val <= 50.0:
                radiation_msv = round(val, 2)
                break

    # 6. Middle Ear Equalization / Sinus Barotrauma
    if EVA_EAR_NEGATIVE_PATTERN.search(cleaned_text):
        ear_fullness = False
    elif EVA_EAR_AFFIRMATIVE_PATTERN.search(cleaned_text):
        # ensure not negated
        m = EVA_EAR_AFFIRMATIVE_PATTERN.search(cleaned_text)
        neg_check = rf"\b(no|without|zero|none|denies)\s+{re.escape(m.group(0))}\b"
        if not re.search(neg_check, cleaned_text, re.IGNORECASE):
            ear_fullness = True

    # 7. Joint / Musculoskeletal Pain
    if EVA_JOINT_NEGATIVE_PATTERN.search(cleaned_text):
        joint_pain = False
    elif EVA_JOINT_AFFIRMATIVE_PATTERN.search(cleaned_text):
        m = EVA_JOINT_AFFIRMATIVE_PATTERN.search(cleaned_text)
        neg_check = rf"\b(no|without|zero|none|denies)\s+{re.escape(m.group(0))}\b"
        if not re.search(neg_check, cleaned_text, re.IGNORECASE):
            joint_pain = True
            loc_match = re.search(r"\b(shoulder|knee|elbow|wrist|ankle|hip|finger|back)\b", cleaned_text, re.IGNORECASE)
            if loc_match:
                joint_location = loc_match.group(1).lower()

    # 8. Range of Motion (ROM %)
    rom_m = EVA_ROM_PATTERN.search(cleaned_text)
    if rom_m:
        val = float(rom_m.group(1))
        if 0.0 <= val <= 100.0:
            rom = round(val, 1)

    # 9. SpO2 %
    spo2_m = EVA_SPO2_PATTERN.search(cleaned_text)
    if spo2_m:
        val = float(spo2_m.group(1))
        if 70.0 <= val <= 100.0:
            spo2 = round(val, 1)

    # 10. Respiratory Rate
    resp_m = EVA_RESP_RATE_PATTERN.search(cleaned_text)
    if resp_m:
        val = int(resp_m.group(1))
        if 8 <= val <= 40:
            resp_rate = val

    # 11. Perfusion Index
    pi_m = EVA_PERFUSION_PATTERN.search(cleaned_text)
    if pi_m:
        val = float(pi_m.group(1))
        if 0.0 <= val <= 20.0:
            perfusion = round(val, 2)

    # 12. Circumference Delta
    circ_m = EVA_CIRCUMFERENCE_PATTERN.search(cleaned_text)
    if circ_m:
        val = float(circ_m.group(1))
        if val >= 0.0:
            circumference = round(val, 1)

    # 13. POCUS Effusion
    if EVA_POCUS_NEGATIVE_PATTERN.search(cleaned_text):
        pocus_effusion = False
    elif EVA_POCUS_AFFIRMATIVE_PATTERN.search(cleaned_text):
        pocus_effusion = True

    # If nothing detected, return None
    if (
        hr is None
        and sys_bp is None
        and dia_bp is None
        and sleep_24h is None
        and sleep_48h is None
        and radiation_msv is None
        and ear_fullness is None
        and joint_pain is None
        and rom is None
        and circumference is None
        and pocus_effusion is None
        and spo2 is None
        and resp_rate is None
        and perfusion is None
    ):
        return None

    try:
        return BatchRecordEVAVitalsPayload(
            heart_rate=hr,
            systolic_bp=sys_bp,
            diastolic_bp=dia_bp,
            sleep_last_24h=sleep_24h,
            sleep_last_48h=sleep_48h,
            recent_radiation_msv=radiation_msv,
            ear_fullness_sinus_block=ear_fullness,
            joint_musculoskeletal_pain=joint_pain,
            joint_location=joint_location,
            range_of_motion_percent=rom,
            circumference_delta_cm=circumference,
            pocus_effusion_detected=pocus_effusion,
            spo2_percentage=spo2,
            respiratory_rate_bpm=resp_rate,
            perfusion_index=perfusion,
        )
    except ValidationError:
        return None


def has_eva_vitals(payload: Optional[BatchRecordEVAVitalsPayload]) -> bool:
    """Returns True if at least one quantitative EVA metric or clinical screening flag is present."""
    if not payload:
        return False
    return any(
        v is not None
        for v in (
            payload.heart_rate,
            payload.systolic_bp,
            payload.diastolic_bp,
            payload.sleep_last_24h,
            payload.sleep_last_48h,
            payload.recent_radiation_msv,
            payload.ear_fullness_sinus_block,
            payload.joint_musculoskeletal_pain,
            payload.range_of_motion_percent,
            payload.circumference_delta_cm,
            payload.pocus_effusion_detected,
            payload.spo2_percentage,
            payload.respiratory_rate_bpm,
            payload.perfusion_index,
        )
    )


def format_verbal_eva_summary(payload: BatchRecordEVAVitalsPayload, callsign: str = "Astronaut") -> str:
    """
    Constructs a concise spoken verbal confirmation summary of EVA vitals for TTS.
    """
    parts: List[str] = []
    if payload.heart_rate is not None:
        parts.append(f"Pre-EVA pulse {payload.heart_rate} bpm")
    if payload.systolic_bp is not None and payload.diastolic_bp is not None:
        parts.append(f"BP {payload.systolic_bp}/{payload.diastolic_bp} mmHg")
    if payload.sleep_last_24h is not None:
        parts.append(f"sleep {payload.sleep_last_24h:g} hours")
    if payload.sleep_last_48h is not None:
        parts.append(f"48h sleep {payload.sleep_last_48h:g} hours")
    if payload.recent_radiation_msv is not None:
        parts.append(f"dosimeter {payload.recent_radiation_msv} mSv")
    if payload.ear_fullness_sinus_block is True:
        parts.append("ear fullness detected")
    elif payload.ear_fullness_sinus_block is False:
        parts.append("ear equalization nominal")
    if payload.joint_musculoskeletal_pain is True:
        loc = f" in {payload.joint_location}" if payload.joint_location else ""
        parts.append(f"joint discomfort reported{loc}")
    elif payload.joint_musculoskeletal_pain is False:
        parts.append("joints nominal")
    if payload.range_of_motion_percent is not None:
        parts.append(f"ROM {payload.range_of_motion_percent:g}%")
    if payload.spo2_percentage is not None:
        parts.append(f"SpO2 {payload.spo2_percentage:g}%")

    if not parts:
        return f"{callsign}, no EVA vitals were recognized."

    return f"Logged EVA vitals for {callsign}: {', '.join(parts)}."


def is_eva_checkup_initiation(text: str) -> bool:
    """Checks whether the user's message requests to start the EVA checkup interview."""
    t = text.strip().lower()
    if EVA_CHECKUP_INITIATION_PATTERN.search(t):
        return True
    return t in (
        "start eva checkup",
        "begin eva checkup",
        "eva checkup",
        "start pre-breathe checkup",
        "begin pre-breathe checkup",
        "start eva readiness checkup",
        "conduct eva checkup",
        "run eva checkup",
    )


def is_eva_submission_intent(text: str) -> bool:
    """Checks whether the user's message expresses intent to evaluate or submit EVA clearance."""
    t = text.strip().lower()
    if EVA_SUBMISSION_PATTERN.search(t):
        return True
    return t in (
        "evaluate eva clearance",
        "submit eva assessment",
        "evaluate eva readiness",
        "submit eva",
        "finalize eva clearance",
        "finalize eva assessment",
        "evaluate eva",
        "submit eva form",
    )


# ---------------------------------------------------------------------------
# Fatigue Readiness Slot Filling Patterns & Functions
# ---------------------------------------------------------------------------

FATIGUE_SLEEP_PATTERNS = [
    re.compile(r"(?:slept|sleep|rest)(?:\s*(?:for|duration|was|is|logged|:))?\s*(\b\d+(?:\.\d+)?)\s*(?:hours|hrs|h)?\b", re.IGNORECASE),
]

FATIGUE_QUALITY_PATTERNS = [
    re.compile(r"(?:sleep\s+)?quality(?:\s*(?:rating|score))?(?:\s*(?:was|is|at|:))?\s*(\b[1-9]|10)\b(?:\s*(?:\/|out\s+of)\s*10)?", re.IGNORECASE),
]

FATIGUE_LEVEL_PATTERNS = [
    re.compile(r"(?:subjective\s+)?(?:fatigue|tiredness|exhaustion|strain)(?:\s*(?:level|rating|score))?(?:\s*(?:was|is|at|:))?\s*(\b[1-9]|10)\b(?:\s*(?:\/|out\s+of)\s*10)?", re.IGNORECASE),
]

FATIGUE_REACTION_PATTERNS = [
    re.compile(r"(?:reaction\s+time|latency|reaction\s+speed)(?:\s*(?:was|is|at|:))?\s*(\b\d{3,4})\s*(?:ms|milliseconds)?\b", re.IGNORECASE),
    re.compile(r"\b(\b\d{3,4})\s*(?:ms|milliseconds)\b", re.IGNORECASE),
]

FATIGUE_SUBMISSION_PATTERN = re.compile(
    r"\b(calculate|submit|evaluate|finalize)\s+(?:fatigue\s+(?:index|readiness|performance|assessment|score)|(?:fatigue\s+)?index|fatigue\s+score)\b",
    re.IGNORECASE,
)

FATIGUE_CHECKUP_INITIATION_PATTERN = re.compile(
    r"\b(start|begin|run|conduct)\s+(?:fatigue|alertness|cognitive)\s+checkup\b",
    re.IGNORECASE,
)


def extract_fatigue_vitals_from_natural_language(text: str) -> Optional[BatchRecordFatigueVitalsPayload]:
    """
    Parses natural language spoken transcripts to extract structured fatigue parameters:
    sleep hours logged, sleep quality rating (1-10), subjective fatigue (1-10),
    and psychomotor reaction latency (ms).
    """
    if not text:
        return None

    cleaned_text = text.strip()
    sleep_logged: Optional[float] = None
    quality_score: Optional[int] = None
    fatigue_score: Optional[int] = None
    reaction_ms: Optional[int] = None

    # 1. Sleep Hours Logged
    for p in FATIGUE_SLEEP_PATTERNS:
        m = p.search(cleaned_text)
        if m:
            val = float(m.group(1))
            if 0.0 <= val <= 24.0:
                sleep_logged = round(val, 1)
                break

    # 2. Sleep Quality Rating (1-10)
    for p in FATIGUE_QUALITY_PATTERNS:
        m = p.search(cleaned_text)
        if m:
            val = int(m.group(1))
            if 1 <= val <= 10:
                quality_score = val
                break

    # 3. Subjective Fatigue Rating (1-10)
    for p in FATIGUE_LEVEL_PATTERNS:
        m = p.search(cleaned_text)
        if m:
            val = int(m.group(1))
            if 1 <= val <= 10:
                fatigue_score = val
                break

    # 4. Reaction Latency (ms: 100 - 2000)
    for p in FATIGUE_REACTION_PATTERNS:
        m = p.search(cleaned_text)
        if m:
            val = int(m.group(1))
            if 100 <= val <= 2000:
                reaction_ms = val
                break

    if (
        sleep_logged is None
        and quality_score is None
        and fatigue_score is None
        and reaction_ms is None
    ):
        return None

    try:
        return BatchRecordFatigueVitalsPayload(
            sleep_hours_logged=sleep_logged,
            sleep_quality_rating=quality_score,
            subjective_fatigue=fatigue_score,
            reaction_time_ms=reaction_ms,
        )
    except ValidationError:
        return None


def has_fatigue_vitals(payload: Optional[BatchRecordFatigueVitalsPayload]) -> bool:
    """Returns True if at least one fatigue parameter is present."""
    if not payload:
        return False
    return any(
        v is not None
        for v in (
            payload.sleep_hours_logged,
            payload.sleep_quality_rating,
            payload.subjective_fatigue,
            payload.reaction_time_ms,
        )
    )


def format_verbal_fatigue_summary(payload: BatchRecordFatigueVitalsPayload, callsign: str = "Astronaut") -> str:
    """
    Constructs a concise spoken verbal confirmation summary of fatigue vitals for TTS.
    """
    parts: List[str] = []
    if payload.sleep_hours_logged is not None:
        parts.append(f"Sleep {payload.sleep_hours_logged:g} hours")
    if payload.sleep_quality_rating is not None:
        parts.append(f"quality {payload.sleep_quality_rating}/10")
    if payload.subjective_fatigue is not None:
        parts.append(f"fatigue {payload.subjective_fatigue}/10")
    if payload.reaction_time_ms is not None:
        parts.append(f"reaction latency {payload.reaction_time_ms} ms")

    if not parts:
        return f"{callsign}, no fatigue metrics were recognized."

    return f"Logged rest data for {callsign}: {', '.join(parts)}."


def is_fatigue_checkup_initiation(text: str) -> bool:
    """Checks whether the user's message requests to start the fatigue checkup interview."""
    t = text.strip().lower()
    if FATIGUE_CHECKUP_INITIATION_PATTERN.search(t):
        return True
    return t in (
        "start fatigue checkup",
        "begin fatigue checkup",
        "fatigue checkup",
        "start alertness checkup",
        "conduct fatigue checkup",
        "run fatigue checkup",
        "start cognitive checkup",
    )


def is_fatigue_submission_intent(text: str) -> bool:
    """Checks whether the user's message expresses intent to calculate or submit fatigue assessment."""
    t = text.strip().lower()
    if FATIGUE_SUBMISSION_PATTERN.search(t):
        return True
    return t in (
        "calculate fatigue index",
        "submit fatigue assessment",
        "calculate fatigue score",
        "submit fatigue",
        "evaluate fatigue index",
        "finalize fatigue assessment",
        "calculate index",
        "submit fatigue form",
    )
