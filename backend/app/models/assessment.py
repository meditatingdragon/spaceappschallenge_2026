from __future__ import annotations
from datetime import datetime
from uuid import UUID, uuid4
from sqlalchemy import DateTime, Float, ForeignKey, Index, String, Uuid, func
from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy.types import JSON
from sqlalchemy.orm import Mapped, mapped_column, relationship
from app.models.base import Base

JsonType = JSON().with_variant(JSONB, "postgresql")


class HealthAssessment(Base):
    __tablename__ = "health_assessments"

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
    assessment_type: Mapped[str] = mapped_column(String(20), nullable=False)
    metrics: Mapped[dict] = mapped_column(JsonType, nullable=False)
    score: Mapped[float] = mapped_column(Float, nullable=False)
    status: Mapped[str] = mapped_column(String(20), nullable=False)
    limiting_factors: Mapped[list] = mapped_column(JsonType, default=list, nullable=False)
    hrp_risk_tags: Mapped[list] = mapped_column(JsonType, default=list, nullable=False)
    submitted_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        nullable=False,
        index=True,
    )

    crew_member: Mapped["CrewMember"] = relationship("CrewMember", lazy="selectin")
    mission: Mapped["Mission"] = relationship("Mission", lazy="selectin")

    __table_args__ = (
        Index("ix_assessments_member_date", "crew_member_id", "submitted_at"),
        Index("ix_assessments_mission_type", "mission_id", "assessment_type"),
    )

