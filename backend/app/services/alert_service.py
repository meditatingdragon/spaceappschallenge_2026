from __future__ import annotations
from typing import Any, Dict, List, Optional
from uuid import UUID
from fastapi import HTTPException, status
from sqlalchemy import func, select, update
from sqlalchemy.ext.asyncio import AsyncSession
from app.models.alert import HealthAlert, Notification
from app.models.assessment import HealthAssessment
from app.models.roster import CrewMember
from app.models.telemetry import ActigraphyTelemetry, SleepEpochSummary
from app.schemas.alert import AlertSeverity, NotificationChannel


def evaluate_assessment_alerts(
    assessment: HealthAssessment,
    baselines: Dict[str, Any] | None = None,
) -> List[Dict[str, Any]]:
    alerts: List[Dict[str, Any]] = []
    baselines = baselines or {}
    metrics = assessment.metrics or {}

    base_hr = baselines.get("resting_heart_rate", 70)

    # 1. Critical Fatigue / Sleep Deprivation
    sleep_24h = metrics.get("sleep_last_24h") or metrics.get("sleep_hours_logged") or metrics.get("sleep_hours")
    if sleep_24h is not None and float(sleep_24h) < 4.5:
        alerts.append({
            "mission_id": assessment.mission_id,
            "crew_member_id": assessment.crew_member_id,
            "source_assessment_id": assessment.id,
            "severity": AlertSeverity.CRITICAL.value,
            "category": "FATIGUE",
            "message": f"Severe acute sleep deficit detected ({sleep_24h}h logged in past 24h). Critical risk of cognitive lapse.",
            "recommended_action": "Mandate 8-hour sleep recovery window before scheduled operational duty.",
        })

    # 2. SANS / Neuro-Ocular Warning
    symptoms = [s.lower() for s in metrics.get("symptoms", [])]
    has_blur = any("blur" in s or "vision" in s for s in symptoms)
    has_head_fullness = any("head" in s or "fullness" in s for s in symptoms)
    if has_blur and has_head_fullness:
        alerts.append({
            "mission_id": assessment.mission_id,
            "crew_member_id": assessment.crew_member_id,
            "source_assessment_id": assessment.id,
            "severity": AlertSeverity.ELEVATED.value,
            "category": "SANS_NEURO_OCULAR",
            "message": "Neuro-ocular risk indicator cluster (visual blurring with cephalic fluid shift / head fullness).",
            "recommended_action": "Perform fundoscopy check, optical coherence tomography (OCT) scan, and monitor intracranial pressure signs.",
        })

    # 3. Cardiovascular Drift / Tachycardia
    hr = metrics.get("heart_rate")
    if hr is not None and int(hr) > (base_hr * 1.25):
        alerts.append({
            "mission_id": assessment.mission_id,
            "crew_member_id": assessment.crew_member_id,
            "source_assessment_id": assessment.id,
            "severity": AlertSeverity.ELEVATED.value,
            "category": "CARDIOVASCULAR",
            "message": f"Cardiovascular deconditioning / tachycardia detected ({hr} bpm vs {base_hr} bpm baseline).",
            "recommended_action": "Increase targeted lower body negative pressure (LBNP) countermeasure protocol and recheck hydration.",
        })

    # 4. Radiation Threshold
    rad = metrics.get("recent_radiation_msv")
    if rad is not None and float(rad) > 1.0:
        sev = AlertSeverity.CRITICAL.value if float(rad) > 2.0 else AlertSeverity.ELEVATED.value
        alerts.append({
            "mission_id": assessment.mission_id,
            "crew_member_id": assessment.crew_member_id,
            "source_assessment_id": assessment.id,
            "severity": sev,
            "category": "RADIATION",
            "message": f"Cabin radiation dosimeter threshold breach ({rad} mSv).",
            "recommended_action": "Verify habitat storm shelter shielding integrity and inspect active dosimeters.",
        })

    # 5. Febrile Condition
    temp = metrics.get("body_temperature")
    if temp is not None and float(temp) > 38.0:
        alerts.append({
            "mission_id": assessment.mission_id,
            "crew_member_id": assessment.crew_member_id,
            "source_assessment_id": assessment.id,
            "severity": AlertSeverity.CRITICAL.value,
            "category": "HOSTILE_ENVIRONMENT",
            "message": f"Astronaut febrile condition detected ({temp}°C).",
            "recommended_action": "Initiate medical isolation protocol and diagnostic microbiological blood panel.",
        })

    # 6. EVA Not Ready
    if assessment.assessment_type == "EVA" and assessment.status == "NOT_READY":
        limiting_str = ", ".join(assessment.limiting_factors or [])
        alerts.append({
            "mission_id": assessment.mission_id,
            "crew_member_id": assessment.crew_member_id,
            "source_assessment_id": assessment.id,
            "severity": AlertSeverity.ELEVATED.value,
            "category": "EVA_READINESS",
            "message": f"Pre-EVA readiness gate failed (Status: NOT_READY). Factors: {limiting_str or 'Score below clearance minimum'}.",
            "recommended_action": "Disqualify astronaut from scheduled EVA airlock cycle. Flight surgeon review required.",
        })

    return alerts


async def process_assessment_alerts(
    db: AsyncSession,
    assessment: HealthAssessment,
    baselines: Dict[str, Any] | None = None,
) -> List[HealthAlert]:
    alerts_data = evaluate_assessment_alerts(assessment, baselines)
    created_alerts: List[HealthAlert] = []

    for item in alerts_data:
        alert = HealthAlert(
            mission_id=item["mission_id"],
            crew_member_id=item["crew_member_id"],
            source_assessment_id=item["source_assessment_id"],
            severity=item["severity"],
            category=item["category"],
            message=item["message"],
            recommended_action=item["recommended_action"],
            acknowledged=False,
        )
        db.add(alert)
        await db.flush()

        # Notification channel selection
        channel = (
            NotificationChannel.VOICE.value
            if alert.severity in (AlertSeverity.CRITICAL.value, AlertSeverity.ELEVATED.value)
            else NotificationChannel.UI.value
        )

        notification = Notification(
            mission_id=alert.mission_id,
            crew_member_id=alert.crew_member_id,
            alert_id=alert.id,
            title=f"Health Alert: {alert.category} ({alert.severity})",
            body=alert.message,
            channel=channel,
            is_read=False,
        )
        db.add(notification)
        created_alerts.append(alert)

    if created_alerts:
        await db.commit()

    return created_alerts


async def list_alerts(
    db: AsyncSession,
    crew_member_id: Optional[UUID] = None,
    mission_id: Optional[UUID] = None,
    severity: Optional[str] = None,
    acknowledged: Optional[bool] = None,
) -> List[HealthAlert]:
    query = select(HealthAlert).order_by(HealthAlert.created_at.desc())
    if crew_member_id:
        query = query.where(HealthAlert.crew_member_id == crew_member_id)
    if mission_id:
        query = query.where(HealthAlert.mission_id == mission_id)
    if severity:
        query = query.where(HealthAlert.severity == severity)
    if acknowledged is not None:
        query = query.where(HealthAlert.acknowledged == acknowledged)

    result = await db.execute(query)
    return list(result.scalars().all())


async def acknowledge_alert(db: AsyncSession, alert_id: UUID) -> HealthAlert:
    alert = await db.get(HealthAlert, alert_id)
    if not alert:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Health alert with ID {alert_id} not found",
        )
    alert.acknowledged = True
    await db.commit()
    await db.refresh(alert)
    return alert


async def list_notifications(
    db: AsyncSession,
    crew_member_id: Optional[UUID] = None,
    mission_id: Optional[UUID] = None,
    is_read: Optional[bool] = None,
) -> List[Notification]:
    query = select(Notification).order_by(Notification.created_at.desc())
    if crew_member_id:
        query = query.where(Notification.crew_member_id == crew_member_id)
    if mission_id:
        query = query.where(Notification.mission_id == mission_id)
    if is_read is not None:
        query = query.where(Notification.is_read == is_read)

    result = await db.execute(query)
    return list(result.scalars().all())


async def get_unread_count(db: AsyncSession, crew_member_id: UUID) -> int:
    query = select(func.count(Notification.id)).where(
        Notification.crew_member_id == crew_member_id,
        Notification.is_read == False,
    )
    result = await db.execute(query)
    count = result.scalar_one_or_none()
    return count or 0


async def mark_notification_read(db: AsyncSession, notification_id: UUID) -> Notification:
    notif = await db.get(Notification, notification_id)
    if not notif:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Notification with ID {notification_id} not found",
        )
    notif.is_read = True
    await db.commit()
    await db.refresh(notif)
    return notif


async def mark_all_notifications_read(db: AsyncSession, crew_member_id: UUID) -> int:
    stmt = (
        update(Notification)
        .where(
            Notification.crew_member_id == crew_member_id,
            Notification.is_read == False,
        )
        .values(is_read=True)
    )
    result = await db.execute(stmt)
    await db.commit()
    return result.rowcount or 0


async def evaluate_telemetry_alerts(
    db: AsyncSession,
    crew_member_id: UUID,
    mission_id: UUID,
    baselines: Dict[str, Any] | None = None,
) -> tuple[int, int]:
    baselines = baselines or {}
    base_hr = baselines.get("resting_heart_rate", 70)

    # 1. Fetch latest sleep epoch summary
    epoch_res = await db.execute(
        select(SleepEpochSummary)
        .where(
            SleepEpochSummary.crew_member_id == crew_member_id,
            SleepEpochSummary.mission_id == mission_id,
        )
        .order_by(SleepEpochSummary.sleep_window_end_met.desc())
        .limit(1)
    )
    latest_epoch = epoch_res.scalars().first()

    # 2. Fetch recent actigraphy packets
    telem_res = await db.execute(
        select(ActigraphyTelemetry)
        .where(
            ActigraphyTelemetry.crew_member_id == crew_member_id,
            ActigraphyTelemetry.mission_id == mission_id,
        )
        .order_by(ActigraphyTelemetry.timestamp_met.desc())
        .limit(24)
    )
    recent_packets = list(telem_res.scalars().all())

    candidate_alerts: List[Dict[str, Any]] = []

    # Rule 1: Severe Sleep Debt (< 5.0h)
    if latest_epoch and latest_epoch.total_sleep_hours < 5.0:
        candidate_alerts.append({
            "severity": AlertSeverity.CRITICAL.value,
            "category": "FATIGUE",
            "message": f"Wearable actigraphy records {latest_epoch.total_sleep_hours:.1f}h sleep in past cycle (<5.0h threshold). Critical fatigue risk.",
            "recommended_action": "Mandate immediate 8-hour sleep recovery window before scheduled operational duty or EVA.",
            "notif_title": "Critical Sleep Deficit Alert",
            "notif_body": "Wearable actigraphy records < 5.0h sleep in past 24h. Safety-critical tasks and EVA clearance locked.",
            "channel": NotificationChannel.VOICE.value,
        })

    # Rule 2: Circadian Phase Shift (> 2.5h)
    if latest_epoch and latest_epoch.circadian_phase_shift_hours > 2.5:
        candidate_alerts.append({
            "severity": AlertSeverity.ELEVATED.value,
            "category": "FATIGUE",
            "message": f"Significant circadian phase shift detected ({latest_epoch.circadian_phase_shift_hours:.1f}h phase drift).",
            "recommended_action": "Initiate targeted blue-enriched light therapy countermeasure to realign circadian rhythm.",
            "notif_title": "Circadian Phase Shift Detected",
            "notif_body": f"Circadian phase drift is {latest_epoch.circadian_phase_shift_hours:.1f} hours from flight schedule.",
            "channel": NotificationChannel.UI.value,
        })

    # Rule 3: Resting Heart Rate Drift (> baseline * 1.20)
    resting_packets = [
        p for p in recent_packets
        if p.estimated_state in ("NREM_SLEEP", "RESTING") and p.heart_rate_bpm is not None
    ]
    if resting_packets:
        high_hr_pkt = next((p for p in resting_packets if p.heart_rate_bpm > (base_hr * 1.20)), None)
        if high_hr_pkt:
            candidate_alerts.append({
                "severity": AlertSeverity.ELEVATED.value,
                "category": "CARDIOVASCULAR",
                "message": f"Wearable actigraphy detected resting heart rate drift ({high_hr_pkt.heart_rate_bpm} bpm vs {base_hr} bpm baseline).",
                "recommended_action": "Increase targeted lower body negative pressure (LBNP) countermeasure protocol and recheck hydration.",
                "notif_title": "Cardiovascular Drift Alert",
                "notif_body": f"Resting heart rate ({high_hr_pkt.heart_rate_bpm} bpm) is >20% above nominal baseline ({base_hr} bpm).",
                "channel": NotificationChannel.UI.value,
            })

    # Rule 4: Elevated Micro-Arousals (> 10)
    if latest_epoch and latest_epoch.total_micro_arousals > 10:
        candidate_alerts.append({
            "severity": AlertSeverity.ADVISORY.value,
            "category": "ECLSS_ATMOSPHERIC",
            "message": f"Elevated sleep micro-arousals detected ({latest_epoch.total_micro_arousals} events) indicating atmospheric/CO2 disturbance.",
            "recommended_action": "Inspect habitat CO2 scrubbers, airflow velocities, and cabin environmental telemetry.",
            "notif_title": "Atmospheric Sleep Arousal Warning",
            "notif_body": f"Frequent micro-arousals ({latest_epoch.total_micro_arousals}) detected during sleep period.",
            "channel": NotificationChannel.UI.value,
        })

    alerts_count = 0
    notifs_count = 0

    for item in candidate_alerts:
        # Check duplicate unacknowledged alert
        existing = await db.execute(
            select(HealthAlert).where(
                HealthAlert.crew_member_id == crew_member_id,
                HealthAlert.mission_id == mission_id,
                HealthAlert.category == item["category"],
                HealthAlert.severity == item["severity"],
                HealthAlert.acknowledged == False,
            )
        )
        if existing.scalars().first():
            continue

        alert = HealthAlert(
            mission_id=mission_id,
            crew_member_id=crew_member_id,
            source_assessment_id=None,
            severity=item["severity"],
            category=item["category"],
            message=item["message"],
            recommended_action=item["recommended_action"],
            acknowledged=False,
        )
        db.add(alert)
        await db.flush()
        alerts_count += 1

        notification = Notification(
            mission_id=mission_id,
            crew_member_id=crew_member_id,
            alert_id=alert.id,
            title=item["notif_title"],
            body=item["notif_body"],
            channel=item["channel"],
            is_read=False,
        )
        db.add(notification)
        notifs_count += 1

    return alerts_count, notifs_count


