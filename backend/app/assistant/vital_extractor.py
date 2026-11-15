from __future__ import annotations
import re
from typing import List, Optional
from pydantic import ValidationError
from app.schemas.assistant import BatchRecordVitalsPayload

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
