from __future__ import annotations
from typing import Any, Dict
from app.schemas.assessment import DailyHealthInput, DailyHealthInputEnhanced, ReadinessStatus


def evaluate_daily_health(
    data: DailyHealthInput | DailyHealthInputEnhanced,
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

    # 8. Ocular / SANS Secondary Vitals
    if hasattr(data, "ocular_vitals") and data.ocular_vitals:
        ov = data.ocular_vitals
        max_iop = max(ov.iop_right_eye_mmhg, ov.iop_left_eye_mmhg)
        if max_iop > 21.0:
            score -= 15.0
            limiting_factors.append(f"Elevated Intraocular Pressure ({max_iop:.1f} mmHg > 21.0 mmHg nominal)")
            hrp_tags.append("SANS_NEURO_OCULAR")
            if max_iop > 26.0:
                score -= 15.0
                limiting_factors.append(f"Severe Ocular Hypertension ({max_iop:.1f} mmHg)")

        if ov.near_acuity_logmar and ov.near_acuity_logmar >= 0.3:
            score -= 10.0
            limiting_factors.append("Near visual acuity degradation (LogMAR >= 0.3)")
            hrp_tags.append("SANS_NEURO_OCULAR")

        if ov.amsler_grid_scotoma:
            score -= 15.0
            limiting_factors.append("Central visual field scotoma detected on Amsler grid")
            hrp_tags.append("SANS_NEURO_OCULAR")

    # 9. Respiratory / Hypercapnia Secondary Vitals
    if hasattr(data, "respiratory_vitals") and data.respiratory_vitals:
        rv = data.respiratory_vitals
        if rv.spo2_percentage < 95.0:
            score -= 20.0
            limiting_factors.append(f"Sub-optimal blood oxygen saturation ({rv.spo2_percentage}% SpO2)")
            hrp_tags.append("HOSTILE_CLOSED_ENVIRONMENT")
            if rv.spo2_percentage < 92.0:
                score -= 20.0
                limiting_factors.append(f"Critical hypoxemia ({rv.spo2_percentage}% SpO2)")

        if rv.respiratory_rate_bpm > 22:
            score -= 10.0
            limiting_factors.append(f"Tachypnea / Hyperventilation ({rv.respiratory_rate_bpm} bpm)")

    # 10. Orthostatic Vitals
    if hasattr(data, "orthostatic_vitals") and data.orthostatic_vitals:
        ortho = data.orthostatic_vitals
        delta_hr = ortho.standing_heart_rate - ortho.supine_heart_rate
        delta_sbp = ortho.supine_systolic_bp - ortho.standing_systolic_bp

        if delta_hr >= 30:
            score -= 25.0
            limiting_factors.append(f"Postural Orthostatic Tachycardia (+{delta_hr} bpm standing delta)")
            hrp_tags.append("CARDIOVASCULAR")

        if delta_sbp >= 20:
            score -= 25.0
            limiting_factors.append(f"Orthostatic Hypotension (-{delta_sbp} mmHg standing delta)")
            hrp_tags.append("CARDIOVASCULAR")

    # 11. Joint Vitals
    if hasattr(data, "joint_vitals") and data.joint_vitals:
        jv = data.joint_vitals
        if jv.range_of_motion_percent < 70.0:
            score -= 15.0
            limiting_factors.append(f"Restricted joint range of motion ({jv.joint_location}: {jv.range_of_motion_percent:.1f}%)")
            hrp_tags.append("ALTERED_GRAVITY")
        if jv.pocus_effusion_detected:
            score -= 20.0
            limiting_factors.append(f"Joint effusion detected on ultrasound ({jv.joint_location})")
            hrp_tags.append("ALTERED_GRAVITY")

    # Status classification
    score = max(0.0, round(score, 1))
    if score >= 85.0:
        status = ReadinessStatus.NOMINAL
    elif score >= 65.0:
        status = ReadinessStatus.ADVISORY
    else:
        status = ReadinessStatus.CRITICAL

    # Critical overrides for secondary vitals
    if (
        hasattr(data, "respiratory_vitals")
        and data.respiratory_vitals
        and data.respiratory_vitals.spo2_percentage < 92.0
    ):
        status = ReadinessStatus.CRITICAL
    if (
        hasattr(data, "ocular_vitals")
        and data.ocular_vitals
        and max(data.ocular_vitals.iop_right_eye_mmhg, data.ocular_vitals.iop_left_eye_mmhg) > 26.0
    ):
        status = ReadinessStatus.CRITICAL

    return score, status, limiting_factors, sorted(list(set(hrp_tags)))

