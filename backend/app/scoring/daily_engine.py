from __future__ import annotations
from typing import Any, Dict
from app.schemas.assessment import DailyHealthInput, ReadinessStatus


def evaluate_daily_health(
    data: DailyHealthInput,
    baselines: Dict[str, Any] | None = None,
) -> tuple[float, ReadinessStatus, list[str], list[str]]:
    score = 100.0
    limiting_factors: list[str] = []
    hrp_tags: list[str] = []

    baselines = baselines or {}
    base_hr = baselines.get("resting_heart_rate", 70)
    base_sys = baselines.get("blood_pressure_systolic", 120)
    base_dia = baselines.get("blood_pressure_diastolic", 80)

    # 1. Heart rate baseline comparison
    if data.heart_rate > base_hr * 1.20:
        score -= 20.0
        limiting_factors.append(
            f"Resting heart rate elevated >20% above baseline ({data.heart_rate} bpm vs {base_hr} baseline)"
        )
        hrp_tags.append("CARDIOVASCULAR")

    # 2. Blood pressure check
    if data.systolic_bp > base_sys + 25 or data.diastolic_bp > base_dia + 15:
        score -= 15.0
        limiting_factors.append(
            f"Blood pressure significantly elevated above baseline ({data.systolic_bp}/{data.diastolic_bp} mmHg)"
        )
        hrp_tags.append("CARDIOVASCULAR")

    # 3. Body temperature
    if data.body_temperature > 38.0:
        score -= 30.0
        limiting_factors.append(f"Febrile condition ({data.body_temperature}°C)")
        hrp_tags.append("HOSTILE_CLOSED_ENVIRONMENT")

    # 4. Blood glucose
    if data.blood_glucose > 180.0:
        score -= 15.0
        limiting_factors.append(f"Hyperglycemia detected ({data.blood_glucose} mg/dL)")
    elif data.blood_glucose < 70.0:
        score -= 15.0
        limiting_factors.append(f"Hypoglycemia detected ({data.blood_glucose} mg/dL)")

    # 5. Sleep duration
    if data.sleep_hours < 5.0:
        score -= 25.0
        limiting_factors.append("Severe acute sleep deficit (<5 hours logged)")
        hrp_tags.append("ISOLATION_CONFINEMENT")
    elif data.sleep_hours < 6.5:
        score -= 10.0
        limiting_factors.append("Sub-optimal sleep duration (<6.5 hours logged)")

    # 6. SANS (Spaceflight Associated Neuro-ocular Syndrome) symptom clustering
    symptoms_lower = [s.lower() for s in data.symptoms]
    has_blur = any("blur" in s or "vision" in s for s in symptoms_lower)
    has_head_fullness = any("head" in s or "fullness" in s for s in symptoms_lower)

    if has_blur and has_head_fullness:
        score -= 35.0
        limiting_factors.append(
            "SANS symptom cluster detected (visual blurring and cephalic fluid shift / head fullness)"
        )
        hrp_tags.extend(["SANS_NEURO_OCULAR", "ALTERED_GRAVITY"])
    elif has_blur or has_head_fullness:
        score -= 15.0
        limiting_factors.append("Neuro-ocular / cephalic fluid shift symptom reported")
        hrp_tags.append("ALTERED_GRAVITY")

    # 7. Mood assessment
    if data.mood_score <= 3:
        score -= 15.0
        limiting_factors.append(f"Low psychological wellness index (mood: {data.mood_score}/10)")
        hrp_tags.append("ISOLATION_CONFINEMENT")

    # Status classification
    if score >= 85.0:
        status = ReadinessStatus.NOMINAL
    elif score >= 65.0:
        status = ReadinessStatus.ADVISORY
    else:
        status = ReadinessStatus.CRITICAL

    return max(0.0, score), status, limiting_factors, sorted(list(set(hrp_tags)))

