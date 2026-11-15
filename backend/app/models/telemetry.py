from __future__ import annotations
from datetime import datetime
from typing import TYPE_CHECKING, Optional
from uuid import UUID, uuid4
from sqlalchemy import Boolean, DateTime, Float, ForeignKey, Index, Integer, String, Uuid, func
from sqlalchemy.orm import Mapped, mapped_column, relationship
from app.models.base import Base

if TYPE_CHECKING:
    from app.models.roster import CrewMember, Mission


class ActigraphyTelemetry(Base):
    __tablename__ = "actigraphy_telemetry"

    id: Mapped[UUID] = mapped_column(Uuid(as_uuid=True), primary_key=True, default=uuid4)
    crew_member_id: Mapped[UUID] = mapped_column(
        Uuid(as_uuid=True),
        ForeignKey("crew_members.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    mission_id: Mapped[UUID] = mapped_column(
        Uuid(as_uuid=True),
        ForeignKey("missions.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    timestamp_met: Mapped[float] = mapped_column(Float, nullable=False)
    recorded_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False)
    sampling_interval_min: Mapped[int] = mapped_column(Integer, nullable=False, default=15)
    activity_count: Mapped[int] = mapped_column(Integer, nullable=False)
    estimated_state: Mapped[str] = mapped_column(String(20), nullable=False)
    heart_rate_bpm: Mapped[Optional[int]] = mapped_column(Integer, nullable=True)
    heart_rate_variability_ms: Mapped[Optional[float]] = mapped_column(Float, nullable=True)
    skin_temperature_celsius: Mapped[Optional[float]] = mapped_column(Float, nullable=True)
    micro_arousal_detected: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    sync_status: Mapped[str] = mapped_column(String(20), default="ONLINE", nullable=False)

    crew_member: Mapped["CrewMember"] = relationship("CrewMember", lazy="selectin")
    mission: Mapped["Mission"] = relationship("Mission", lazy="selectin")

    __table_args__ = (
        Index("ix_actigraphy_member_met", "crew_member_id", "timestamp_met"),
        Index("ix_actigraphy_mission_met", "mission_id", "timestamp_met"),
        Index("ix_actigraphy_recorded_at", "recorded_at"),
    )


class SleepEpochSummary(Base):
    __tablename__ = "sleep_epoch_summaries"

    id: Mapped[UUID] = mapped_column(Uuid(as_uuid=True), primary_key=True, default=uuid4)
    crew_member_id: Mapped[UUID] = mapped_column(
        Uuid(as_uuid=True),
        ForeignKey("crew_members.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    mission_id: Mapped[UUID] = mapped_column(
        Uuid(as_uuid=True),
        ForeignKey("missions.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    sleep_window_start_met: Mapped[float] = mapped_column(Float, nullable=False)
    sleep_window_end_met: Mapped[float] = mapped_column(Float, nullable=False)
    total_sleep_hours: Mapped[float] = mapped_column(Float, nullable=False)
    nrem_hours: Mapped[float] = mapped_column(Float, nullable=False)
    rem_hours: Mapped[float] = mapped_column(Float, nullable=False)
    efficiency_percentage: Mapped[float] = mapped_column(Float, nullable=False)
    latency_to_sleep_min: Mapped[int] = mapped_column(Integer, nullable=False)
    total_micro_arousals: Mapped[int] = mapped_column(Integer, nullable=False)
    circadian_phase_shift_hours: Mapped[float] = mapped_column(Float, default=0.0, nullable=False)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        nullable=False,
    )

    crew_member: Mapped["CrewMember"] = relationship("CrewMember", lazy="selectin")
    mission: Mapped["Mission"] = relationship("Mission", lazy="selectin")

    __table_args__ = (
        Index("ix_sleep_epoch_member_window", "crew_member_id", "sleep_window_end_met"),
    )
