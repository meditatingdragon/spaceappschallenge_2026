from __future__ import annotations
from typing import Any, Dict, Optional
from app.schemas.assessment import FatigueCheckInput, ReadinessStatus


def evaluate_fatigue_readiness(
    data: FatigueCheckInput,
    baselines: Dict[str, Any] | None = None,
    actigraphy_summary: Optional[Dict[str, Any]] = None,
) -> tuple[float, ReadinessStatus, list[str], list[str]]:
    score = 100.0
    limiting_factors: list[str] = []
    hrp_tags: list[str] = ["ISOLATION_CONFINEMENT"]

    baselines = baselines or {}
    target_sleep = baselines.get("target_sleep_hours", 8.0)

    sleep_logged = data.sleep_hours_logged
    if actigraphy_summary and "total_sleep_hours" in actigraphy_summary and actigraphy_summary["total_sleep_hours"] is not None:
        sleep_logged = float(actigraphy_summary["total_sleep_hours"])

    sleep_debt = max(0.0, target_sleep - sleep_logged)

    # 1. Sleep debt penalty
    if sleep_debt > 0.0:
        penalty = min(40.0, sleep_debt * 12.0)
        score -= penalty
        if sleep_debt >= 3.0:
            limiting_factors.append(f"Acute cumulative sleep debt ({sleep_debt:.1f}h below target)")
            hrp_tags.append("CIRCADIAN_DESYNCHRONIZATION")
        elif sleep_debt >= 1.5:
            limiting_factors.append(f"Mild sleep debt ({sleep_debt:.1f}h below target)")

    # 1b. Actigraphy objective fragmentation and efficiency penalties
    if actigraphy_summary:
        micro_arousals = int(actigraphy_summary.get("total_micro_arousals", 0))
        efficiency = float(actigraphy_summary.get("efficiency_percentage", 100.0))

        if micro_arousals > 0:
            arousal_penalty = min(20.0, micro_arousals * 2.5)
            score -= arousal_penalty
            limiting_factors.append(
                f"Sleep fragmentation ({micro_arousals} micro-arousals detected via actigraphy)"
            )
            if arousal_penalty >= 10.0:
                hrp_tags.append("COGNITIVE_PERFORMANCE")

        if efficiency < 100.0:
            eff_penalty = max(0.0, (100.0 - efficiency) * 0.25)
            score -= eff_penalty
            if efficiency < 85.0:
                limiting_factors.append(f"Sub-optimal sleep efficiency ({efficiency:.1f}%)")

    # 2. Sleep quality rating penalty (1 to 10 scale)
    if data.sleep_quality_rating <= 4:
        score -= (5 - data.sleep_quality_rating) * 5.0
        limiting_factors.append(
            f"Poor subjective sleep restfulness ({data.sleep_quality_rating}/10)"
        )

    # 3. Subjective fatigue rating (1 = fresh, 10 = exhausted)
    if data.subjective_fatigue >= 7:
        score -= (data.subjective_fatigue - 5) * 6.0
        if data.subjective_fatigue >= 8:
            limiting_factors.append(
                f"Severe subjective fatigue reported ({data.subjective_fatigue}/10)"
            )
        else:
            limiting_factors.append(
                f"Elevated subjective fatigue reported ({data.subjective_fatigue}/10)"
            )

    # 4. Reaction time test (psychomotor vigilance benchmark ~250ms)
    if data.reaction_time_ms is not None:
        if data.reaction_time_ms > 400:
            latency_excess = data.reaction_time_ms - 400
            score -= min(25.0, latency_excess * 0.1)
            limiting_factors.append(
                f"Psychomotor vigilance latency degradation ({data.reaction_time_ms} ms vs 250 ms benchmark)"
            )
            hrp_tags.append("COGNITIVE_PERFORMANCE")

    score = max(0.0, round(score, 1))

    # Status classification
    if score >= 80.0:
        status = ReadinessStatus.READY
    elif score >= 55.0:
        status = ReadinessStatus.CAUTION
    else:
        status = ReadinessStatus.NOT_READY

    return score, status, limiting_factors, sorted(list(set(hrp_tags)))
