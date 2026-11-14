from __future__ import annotations
from app.schemas.assessment import EVACheckInput, EVACheckInputEnhanced, ReadinessStatus


def evaluate_eva_readiness(
    data: EVACheckInput | EVACheckInputEnhanced,
) -> tuple[float, ReadinessStatus, list[str], list[str]]:
    score = 100.0
    limiting_factors: list[str] = []
    hrp_tags: list[str] = ["ALTERED_GRAVITY"]

    # Sleep check
    if data.sleep_last_24h < 5.0:
        score -= 40.0
        limiting_factors.append("Critical sleep deprivation (<5h in past 24h)")
    elif data.sleep_last_24h < 6.0:
        score -= 20.0
        limiting_factors.append("Sub-optimal sleep (<6h in past 24h)")

    # Blood pressure check
    if data.systolic_bp > 140 or data.diastolic_bp > 90:
        score -= 25.0
        limiting_factors.append(
            f"Elevated pre-breathe blood pressure ({data.systolic_bp}/{data.diastolic_bp} mmHg)"
        )
        hrp_tags.append("CARDIOVASCULAR")

    # Heart rate check
    if data.heart_rate > 100:
        score -= 20.0
        limiting_factors.append(f"Pre-breathe tachycardia ({data.heart_rate} bpm)")
    elif data.heart_rate < 45:
        score -= 15.0
        limiting_factors.append(f"Pre-breathe bradycardia ({data.heart_rate} bpm)")

    # Decompression / Barotrauma risk
    if data.ear_fullness_sinus_block:
        score -= 50.0
        limiting_factors.append(
            "Ear fullness / sinus block (Risk of barotrauma during suit depressurization)"
        )
        hrp_tags.append("HOSTILE_ENVIRONMENT")

    # Musculoskeletal check
    if data.joint_musculoskeletal_pain:
        score -= 25.0
        limiting_factors.append("Active joint/musculoskeletal discomfort")

    # Radiation check
    if data.recent_radiation_msv > 1.0:
        score -= 20.0
        limiting_factors.append(
            f"Elevated radiation dosimeter reading ({data.recent_radiation_msv} mSv)"
        )
        hrp_tags.append("RADIATION")

    # Secondary Joint Vitals
    joint_not_ready = False
    if hasattr(data, "joint_vitals") and data.joint_vitals:
        jv = data.joint_vitals
        if jv.range_of_motion_percent < 70.0 or jv.pocus_effusion_detected:
            score -= 30.0
            limiting_factors.append("Joint effusion / restricted mobility contraindicates suit operations")
            hrp_tags.append("ALTERED_GRAVITY")
            joint_not_ready = True

    # Secondary Respiratory Vitals
    respiratory_not_ready = False
    if hasattr(data, "respiratory_vitals") and data.respiratory_vitals:
        rv = data.respiratory_vitals
        if rv.spo2_percentage < 95.0:
            score -= 25.0
            limiting_factors.append(f"Sub-optimal pre-breathe SpO2 ({rv.spo2_percentage}%)")
            hrp_tags.append("HOSTILE_ENVIRONMENT")
            if rv.spo2_percentage < 92.0:
                respiratory_not_ready = True

    score = max(0.0, round(score, 1))

    # Final status assignment
    if (
        data.ear_fullness_sinus_block
        or data.sleep_last_24h < 5.0
        or score < 60.0
        or joint_not_ready
        or respiratory_not_ready
    ):
        status = ReadinessStatus.NOT_READY
    elif score >= 85.0 and data.sleep_last_24h >= 6.0 and not data.joint_musculoskeletal_pain and not joint_not_ready:
        status = ReadinessStatus.READY
    else:
        status = ReadinessStatus.CAUTION

    return score, status, limiting_factors, sorted(list(set(hrp_tags)))

