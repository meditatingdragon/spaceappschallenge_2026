from __future__ import annotations
from datetime import datetime, timedelta, timezone
from typing import List, Optional
from uuid import UUID
from fastapi import HTTPException, status
from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession
from app.models.telemetry import ActigraphyTelemetry, SleepEpochSummary
from app.schemas.telemetry import (
    ActigraphyBatchIngestRequest,
    ActigraphyPacketCreate,
    EstimatedState,
    IngestResultResponse,
    SimulateTelemetryRequest,
    SimulationResultResponse,
    SyncStatus,
)
from app.services.alert_service import evaluate_telemetry_alerts
from app.services.roster_service import get_crew_member_by_id, get_mission_by_id


class TelemetryService:
    @staticmethod
    async def ingest_actigraphy_batch(
        db: AsyncSession,
        payload: ActigraphyBatchIngestRequest,
    ) -> IngestResultResponse:
        # 1. Validate crew member & mission
        member = await get_crew_member_by_id(db, payload.crew_member_id)
        mission = await get_mission_by_id(db, payload.mission_id)

        # 2. Insert packets idempotently
        ingested = 0
        sorted_packets = sorted(payload.packets, key=lambda p: p.timestamp_met)
        for pkt in sorted_packets:
            # Check for existing point
            existing = await db.scalar(
                select(ActigraphyTelemetry).where(
                    ActigraphyTelemetry.crew_member_id == payload.crew_member_id,
                    ActigraphyTelemetry.timestamp_met == pkt.timestamp_met,
                )
            )
            if not existing:
                pkt_data = pkt.model_dump()
                pkt_data["estimated_state"] = (
                    pkt.estimated_state.value
                    if hasattr(pkt.estimated_state, "value")
                    else str(pkt.estimated_state)
                )
                pkt_data["sync_status"] = (
                    pkt.sync_status.value
                    if hasattr(pkt.sync_status, "value")
                    else str(pkt.sync_status)
                )
                row = ActigraphyTelemetry(
                    crew_member_id=payload.crew_member_id,
                    mission_id=payload.mission_id,
                    **pkt_data,
                )
                db.add(row)
                ingested += 1

        await db.flush()

        # 3. Derive sleep epochs if contiguous sleep periods exist
        epochs_count = await TelemetryService.recalculate_sleep_epochs(
            db, payload.crew_member_id, payload.mission_id
        )

        # 4. Trigger alert rules for acute sleep debt or heart rate drift
        alerts_count, notifs_count = await evaluate_telemetry_alerts(
            db, payload.crew_member_id, payload.mission_id, member.baselines
        )

        await db.commit()
        return IngestResultResponse(
            ingested_count=ingested,
            sleep_epochs_generated=epochs_count,
            alerts_triggered=alerts_count,
            notifications_created=notifs_count,
        )

    @staticmethod
    async def get_actigraphy_history(
        db: AsyncSession,
        crew_member_id: UUID,
        start_met: Optional[float] = None,
        end_met: Optional[float] = None,
        limit: int = 100,
    ) -> List[ActigraphyTelemetry]:
        query = select(ActigraphyTelemetry).where(
            ActigraphyTelemetry.crew_member_id == crew_member_id
        )
        if start_met is not None:
            query = query.where(ActigraphyTelemetry.timestamp_met >= start_met)
        if end_met is not None:
            query = query.where(ActigraphyTelemetry.timestamp_met <= end_met)

        query = query.order_by(ActigraphyTelemetry.timestamp_met.asc()).limit(limit)
        result = await db.execute(query)
        return list(result.scalars().all())

    @staticmethod
    async def get_sleep_epoch_summaries(
        db: AsyncSession,
        crew_member_id: UUID,
        limit: int = 5,
    ) -> List[SleepEpochSummary]:
        query = (
            select(SleepEpochSummary)
            .where(SleepEpochSummary.crew_member_id == crew_member_id)
            .order_by(SleepEpochSummary.sleep_window_end_met.desc())
            .limit(limit)
        )
        result = await db.execute(query)
        return list(result.scalars().all())

    @staticmethod
    async def recalculate_sleep_epochs(
        db: AsyncSession,
        crew_member_id: UUID,
        mission_id: UUID,
    ) -> int:
        # Fetch all packets for crew member in temporal order
        res = await db.execute(
            select(ActigraphyTelemetry)
            .where(
                ActigraphyTelemetry.crew_member_id == crew_member_id,
                ActigraphyTelemetry.mission_id == mission_id,
            )
            .order_by(ActigraphyTelemetry.timestamp_met.asc())
        )
        packets = list(res.scalars().all())
        if not packets:
            return 0

        # Group contiguous sleep sessions (NREM_SLEEP, REM_SLEEP, or RESTING with activity < 40)
        sleep_states = {"NREM_SLEEP", "REM_SLEEP", "RESTING"}
        sessions: List[List[ActigraphyTelemetry]] = []
        current_session: List[ActigraphyTelemetry] = []

        for p in packets:
            is_sleep = p.estimated_state in sleep_states and p.activity_count < 80
            if is_sleep:
                if not current_session:
                    current_session.append(p)
                else:
                    prev = current_session[-1]
                    interval_hr = (prev.sampling_interval_min / 60.0)
                    # Contiguous if time gap is within 1.5 intervals
                    if (p.timestamp_met - prev.timestamp_met) <= (interval_hr * 1.75):
                        current_session.append(p)
                    else:
                        sessions.append(current_session)
                        current_session = [p]
            else:
                if current_session:
                    sessions.append(current_session)
                    current_session = []

        if current_session:
            sessions.append(current_session)

        epochs_derived = 0
        for session in sessions:
            # Consider a valid sleep window if it spans at least 1.0 hour (e.g. 4+ packets of 15m)
            interval_hr = session[0].sampling_interval_min / 60.0
            start_met = session[0].timestamp_met
            end_met = round(session[-1].timestamp_met + interval_hr, 2)
            duration_hr = end_met - start_met

            if duration_hr < 1.0 and len(session) < 4:
                continue

            nrem_hours = sum(p.sampling_interval_min for p in session if p.estimated_state == "NREM_SLEEP") / 60.0
            rem_hours = sum(p.sampling_interval_min for p in session if p.estimated_state == "REM_SLEEP") / 60.0
            resting_hours = sum(p.sampling_interval_min for p in session if p.estimated_state == "RESTING") / 60.0

            if (nrem_hours + rem_hours) > 0.0:
                total_sleep_hours = round(nrem_hours + rem_hours, 2)
            else:
                total_sleep_hours = round(resting_hours, 2)

            total_micro_arousals = sum(1 for p in session if p.micro_arousal_detected)
            efficiency = max(30.0, min(100.0, (total_sleep_hours / max(0.1, duration_hr)) * 100.0 - (total_micro_arousals * 1.5)))
            efficiency = round(efficiency, 1)

            # Check if summary already exists for this window
            existing = await db.scalar(
                select(SleepEpochSummary).where(
                    SleepEpochSummary.crew_member_id == crew_member_id,
                    SleepEpochSummary.mission_id == mission_id,
                    func.abs(SleepEpochSummary.sleep_window_start_met - start_met) < 0.35,
                )
            )

            if existing:
                existing.sleep_window_start_met = start_met
                existing.sleep_window_end_met = end_met
                existing.total_sleep_hours = total_sleep_hours
                existing.nrem_hours = round(nrem_hours, 2)
                existing.rem_hours = round(rem_hours, 2)
                existing.efficiency_percentage = efficiency
                existing.latency_to_sleep_min = 15
                existing.total_micro_arousals = total_micro_arousals
            else:
                epoch = SleepEpochSummary(
                    crew_member_id=crew_member_id,
                    mission_id=mission_id,
                    sleep_window_start_met=start_met,
                    sleep_window_end_met=end_met,
                    total_sleep_hours=total_sleep_hours,
                    nrem_hours=round(nrem_hours, 2),
                    rem_hours=round(rem_hours, 2),
                    efficiency_percentage=efficiency,
                    latency_to_sleep_min=15,
                    total_micro_arousals=total_micro_arousals,
                    circadian_phase_shift_hours=0.0,
                )
                db.add(epoch)
            epochs_derived += 1

        await db.flush()
        return epochs_derived

    @staticmethod
    async def simulate_stream(
        db: AsyncSession,
        payload: SimulateTelemetryRequest,
    ) -> SimulationResultResponse:
        member = await get_crew_member_by_id(db, payload.crew_member_id)
        mission = await get_mission_by_id(db, payload.mission_id)

        # Determine start MET
        latest_res = await db.execute(
            select(func.max(ActigraphyTelemetry.timestamp_met)).where(
                ActigraphyTelemetry.crew_member_id == member.id
            )
        )
        max_met = latest_res.scalar_one_or_none()
        start_met = round((max_met + 0.25), 2) if max_met is not None else 0.0

        num_steps = int(payload.duration_hours * 4)  # 15 min packets
        now = datetime.now(timezone.utc)
        base_time = now - timedelta(hours=payload.duration_hours)

        packets: List[ActigraphyPacketCreate] = []

        for i in range(num_steps):
            met = round(start_met + (i * 0.25), 2)
            rec_time = base_time + timedelta(hours=i * 0.25)
            cycle_phase = (met % 24.0)

            if payload.scenario_profile == "NOMINAL_CIRCADIAN":
                if cycle_phase < 16.0:
                    state = EstimatedState.AWAKE
                    activity = 250 + int(100 * ((i % 5) - 2))
                    hr = 70 + (i % 8)
                    hrv = 60.0 + (i % 6)
                    skin_temp = 36.8
                    micro_arousal = False
                else:
                    # Sleep 8h: alternating NREM & REM
                    if (cycle_phase - 16.0) % 2.0 < 1.5:
                        state = EstimatedState.NREM_SLEEP
                        activity = 8 + (i % 5)
                        hr = 54 + (i % 4)
                        hrv = 75.0 + (i % 10)
                    else:
                        state = EstimatedState.REM_SLEEP
                        activity = 15 + (i % 5)
                        hr = 60 + (i % 4)
                        hrv = 68.0 + (i % 8)
                    skin_temp = 36.3
                    micro_arousal = (i % 16 == 0)

            elif payload.scenario_profile == "ACUTE_SLEEP_DEBT":
                # Only 3.5h sleep (from MET cycle 20.5 to 24.0)
                if cycle_phase < 20.5:
                    state = EstimatedState.AWAKE
                    activity = 350 + int(80 * ((i % 4) - 2))
                    hr = 85 + (i % 10)  # Elevated stress HR
                    hrv = 38.0 + (i % 5)  # Depressed HRV
                    skin_temp = 36.9
                    micro_arousal = False
                else:
                    state = EstimatedState.NREM_SLEEP if (i % 3 != 0) else EstimatedState.REM_SLEEP
                    activity = 12 + (i % 6)
                    hr = 64 + (i % 4)
                    hrv = 52.0 + (i % 6)
                    skin_temp = 36.4
                    micro_arousal = (i % 6 == 0)

            elif payload.scenario_profile == "PRE_EVA_RESTLESS":
                # Restless sleep, sleep from 18.5 to 24.0 (5.5h) with 7 micro-arousals
                if cycle_phase < 18.5:
                    state = EstimatedState.AWAKE
                    activity = 300 + (i % 50)
                    hr = 76 + (i % 6)
                    hrv = 50.0 + (i % 8)
                    skin_temp = 36.7
                    micro_arousal = False
                else:
                    state = EstimatedState.NREM_SLEEP if (i % 2 == 0) else EstimatedState.REM_SLEEP
                    activity = 25 + (i % 15)
                    hr = 66 + (i % 5)
                    hrv = 54.0 + (i % 6)
                    skin_temp = 36.4
                    micro_arousal = (i % 3 == 0)

            elif payload.scenario_profile == "CO2_INDUCED_AROUSAL":
                # 8h sleep period with >10 micro-arousals due to elevated CO2
                if cycle_phase < 16.0:
                    state = EstimatedState.AWAKE
                    activity = 280 + (i % 60)
                    hr = 74 + (i % 8)
                    hrv = 55.0 + (i % 7)
                    skin_temp = 36.8
                    micro_arousal = False
                else:
                    state = EstimatedState.NREM_SLEEP if (i % 3 != 0) else EstimatedState.REM_SLEEP
                    activity = 35 + (i % 20)
                    hr = 72 + (i % 6)  # Elevated resting HR
                    hrv = 45.0 + (i % 5)
                    skin_temp = 36.5
                    micro_arousal = (i % 2 == 0)  # Frequent micro-arousals (>10 over 8h)
            else:
                state = EstimatedState.AWAKE
                activity = 200
                hr = 70
                hrv = 60.0
                skin_temp = 36.8
                micro_arousal = False

            packets.append(
                ActigraphyPacketCreate(
                    timestamp_met=met,
                    recorded_at=rec_time,
                    sampling_interval_min=15,
                    activity_count=activity,
                    estimated_state=state,
                    heart_rate_bpm=hr,
                    heart_rate_variability_ms=round(hrv, 1),
                    skin_temperature_celsius=skin_temp,
                    micro_arousal_detected=micro_arousal,
                    sync_status=SyncStatus.ONLINE,
                )
            )

        ingest_payload = ActigraphyBatchIngestRequest(
            crew_member_id=member.id,
            mission_id=mission.id,
            packets=packets,
        )

        ing_res = await TelemetryService.ingest_actigraphy_batch(db, ingest_payload)

        return SimulationResultResponse(
            crew_member_id=member.id,
            mission_id=mission.id,
            scenario_profile=payload.scenario_profile,
            packets_generated=len(packets),
            sleep_epochs_generated=ing_res.sleep_epochs_generated,
            alerts_triggered=ing_res.alerts_triggered,
        )
