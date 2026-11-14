from __future__ import annotations
from datetime import datetime
from typing import TYPE_CHECKING, List, Optional
from uuid import UUID, uuid4
from sqlalchemy import Boolean, DateTime, Float, ForeignKey, Integer, String, Text, Uuid, func
from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy.types import JSON
from sqlalchemy.orm import Mapped, mapped_column, relationship
from app.models.base import Base

if TYPE_CHECKING:
    from app.models.roster import Mission

JsonType = JSON().with_variant(JSONB, "postgresql")


class MissionProfile(Base):
    __tablename__ = "mission_profiles"

    id: Mapped[UUID] = mapped_column(Uuid(as_uuid=True), primary_key=True, default=uuid4)
    mission_id: Mapped[UUID] = mapped_column(
        Uuid(as_uuid=True),
        ForeignKey("missions.id", ondelete="CASCADE"),
        unique=True,
        nullable=False,
        index=True,
    )
    eclss_description: Mapped[str] = mapped_column(Text, nullable=False)
    mission_locations: Mapped[List[str]] = mapped_column(JsonType, nullable=False, default=list)
    cabin_nominal_pressure_kpa: Mapped[float] = mapped_column(Float, nullable=False, default=101.3)
    o2_percentage: Mapped[float] = mapped_column(Float, nullable=False, default=21.0)
    co2_partial_pressure_mmhg: Mapped[float] = mapped_column(Float, nullable=False, default=2.5)
    cabin_temperature_celsius: Mapped[float] = mapped_column(Float, nullable=False, default=21.0)
    relative_humidity_percentage: Mapped[float] = mapped_column(Float, nullable=False, default=45.0)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now(), nullable=False)
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        onupdate=func.now(),
        nullable=False,
    )

    mission: Mapped["Mission"] = relationship("Mission", back_populates="profile")
    space_environment: Mapped[Optional["SpaceEnvironment"]] = relationship(
        "SpaceEnvironment",
        back_populates="profile",
        cascade="all, delete-orphan",
        uselist=False,
        lazy="selectin",
    )
    tasks: Mapped[List["MissionTask"]] = relationship(
        "MissionTask",
        back_populates="profile",
        cascade="all, delete-orphan",
        order_by="MissionTask.order_index",
        lazy="selectin",
    )
    schedule_events: Mapped[List["ScheduleEvent"]] = relationship(
        "ScheduleEvent",
        back_populates="profile",
        cascade="all, delete-orphan",
        order_by="ScheduleEvent.scheduled_met_hours",
        lazy="selectin",
    )

    @property
    def duration_hours(self) -> int:
        if self.mission and self.mission.duration_hours is not None:
            return self.mission.duration_hours
        if self.mission:
            return self.mission.duration_days * 24
        return 0

    @property
    def duration_days(self) -> int:
        if self.mission:
            return self.mission.duration_days
        return 0

    @property
    def tasks_count(self) -> int:
        return len(self.tasks) if self.tasks else 0

    @property
    def schedule_events_count(self) -> int:
        return len(self.schedule_events) if self.schedule_events else 0


class SpaceEnvironment(Base):
    __tablename__ = "space_environments"

    id: Mapped[UUID] = mapped_column(Uuid(as_uuid=True), primary_key=True, default=uuid4)
    profile_id: Mapped[UUID] = mapped_column(
        Uuid(as_uuid=True),
        ForeignKey("mission_profiles.id", ondelete="CASCADE"),
        unique=True,
        nullable=False,
        index=True,
    )
    surface_location_lat: Mapped[Optional[float]] = mapped_column(Float, nullable=True)
    surface_location_lon: Mapped[Optional[float]] = mapped_column(Float, nullable=True)
    surface_location_name: Mapped[str] = mapped_column(String(150), nullable=False)
    surface_temperature_kelvin: Mapped[float] = mapped_column(Float, nullable=False)
    temperature_gradient_k_per_hr: Mapped[float] = mapped_column(Float, nullable=False)
    micrometeoroid_flux: Mapped[float] = mapped_column(Float, nullable=False)
    dust_particulate_index: Mapped[float] = mapped_column(Float, nullable=False)
    cosmic_radiation_gcr_msv_day: Mapped[float] = mapped_column(Float, nullable=False)
    gravity_profile_g: Mapped[float] = mapped_column(Float, nullable=False)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now(), nullable=False)

    profile: Mapped["MissionProfile"] = relationship("MissionProfile", back_populates="space_environment")


class MissionTask(Base):
    __tablename__ = "mission_tasks"

    id: Mapped[UUID] = mapped_column(Uuid(as_uuid=True), primary_key=True, default=uuid4)
    profile_id: Mapped[UUID] = mapped_column(
        Uuid(as_uuid=True),
        ForeignKey("mission_profiles.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    task_id: Mapped[str] = mapped_column(String(32), nullable=False)
    title: Mapped[str] = mapped_column(String(150), nullable=False)
    description: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    priority: Mapped[str] = mapped_column(String(20), nullable=False, default="MEDIUM")
    estimated_duration_hours: Mapped[float] = mapped_column(Float, nullable=False)
    assigned_roles: Mapped[List[str]] = mapped_column(JsonType, nullable=False, default=list)
    phase: Mapped[str] = mapped_column(String(64), nullable=False)
    order_index: Mapped[int] = mapped_column(Integer, nullable=False, default=0)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now(), nullable=False)

    profile: Mapped["MissionProfile"] = relationship("MissionProfile", back_populates="tasks")


class ScheduleEvent(Base):
    __tablename__ = "schedule_events"

    id: Mapped[UUID] = mapped_column(Uuid(as_uuid=True), primary_key=True, default=uuid4)
    profile_id: Mapped[UUID] = mapped_column(
        Uuid(as_uuid=True),
        ForeignKey("mission_profiles.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    event_id: Mapped[str] = mapped_column(String(32), nullable=False)
    title: Mapped[str] = mapped_column(String(150), nullable=False)
    description: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    event_type: Mapped[str] = mapped_column(String(32), nullable=False)
    severity_risk_level: Mapped[str] = mapped_column(String(20), nullable=False, default="ROUTINE")
    scheduled_met_hours: Mapped[float] = mapped_column(Float, nullable=False)
    estimated_duration_hours: Mapped[float] = mapped_column(Float, nullable=False)
    requires_pre_objective_screening: Mapped[bool] = mapped_column(Boolean, nullable=False, default=False)
    pre_screening_lead_time_hours: Mapped[float] = mapped_column(Float, nullable=False, default=24.0)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now(), nullable=False)

    profile: Mapped["MissionProfile"] = relationship("MissionProfile", back_populates="schedule_events")
