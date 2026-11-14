"""002 create health assessments table

Revision ID: 002
Revises: 001
Create Date: 2026-11-14 12:05:00.000000

"""
from __future__ import annotations
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects import postgresql

# revision identifiers, used by Alembic.
revision: str = "002"
down_revision: Union[str, None] = "001"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None

json_type = sa.JSON().with_variant(postgresql.JSONB, "postgresql")


def upgrade() -> None:
    op.create_table(
        "health_assessments",
        sa.Column("id", sa.Uuid(as_uuid=True), primary_key=True, nullable=False),
        sa.Column(
            "crew_member_id",
            sa.Uuid(as_uuid=True),
            sa.ForeignKey("crew_members.id", ondelete="CASCADE"),
            nullable=False,
        ),
        sa.Column(
            "mission_id",
            sa.Uuid(as_uuid=True),
            sa.ForeignKey("missions.id", ondelete="CASCADE"),
            nullable=False,
        ),
        sa.Column("assessment_type", sa.String(length=20), nullable=False),
        sa.Column("metrics", json_type, nullable=False),
        sa.Column("score", sa.Float(), nullable=False),
        sa.Column("status", sa.String(length=20), nullable=False),
        sa.Column("limiting_factors", json_type, nullable=False),
        sa.Column("hrp_risk_tags", json_type, nullable=False),
        sa.Column(
            "submitted_at",
            sa.DateTime(timezone=True),
            server_default=sa.text("CURRENT_TIMESTAMP"),
            nullable=False,
        ),
    )
    op.create_index(
        op.f("ix_health_assessments_crew_member_id"),
        "health_assessments",
        ["crew_member_id"],
        unique=False,
    )
    op.create_index(
        op.f("ix_health_assessments_mission_id"),
        "health_assessments",
        ["mission_id"],
        unique=False,
    )
    op.create_index(
        op.f("ix_health_assessments_submitted_at"),
        "health_assessments",
        ["submitted_at"],
        unique=False,
    )
    op.create_index(
        "ix_assessments_member_date",
        "health_assessments",
        ["crew_member_id", "submitted_at"],
        unique=False,
    )
    op.create_index(
        "ix_assessments_mission_type",
        "health_assessments",
        ["mission_id", "assessment_type"],
        unique=False,
    )


def downgrade() -> None:
    op.drop_index("ix_assessments_mission_type", table_name="health_assessments")
    op.drop_index("ix_assessments_member_date", table_name="health_assessments")
    op.drop_index(op.f("ix_health_assessments_submitted_at"), table_name="health_assessments")
    op.drop_index(op.f("ix_health_assessments_mission_id"), table_name="health_assessments")
    op.drop_index(op.f("ix_health_assessments_crew_member_id"), table_name="health_assessments")
    op.drop_table("health_assessments")

