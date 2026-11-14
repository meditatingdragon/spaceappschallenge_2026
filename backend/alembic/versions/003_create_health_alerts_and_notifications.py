"""003 create health alerts and notifications

Revision ID: 003
Revises: 002
Create Date: 2026-11-14 12:10:00.000000

"""
from __future__ import annotations
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa

# revision identifiers, used by Alembic.
revision: str = "003"
down_revision: Union[str, None] = "002"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    # 1. health_alerts
    op.create_table(
        "health_alerts",
        sa.Column("id", sa.Uuid(as_uuid=True), primary_key=True, nullable=False),
        sa.Column(
            "mission_id",
            sa.Uuid(as_uuid=True),
            sa.ForeignKey("missions.id", ondelete="CASCADE"),
            nullable=False,
        ),
        sa.Column(
            "crew_member_id",
            sa.Uuid(as_uuid=True),
            sa.ForeignKey("crew_members.id", ondelete="CASCADE"),
            nullable=False,
        ),
        sa.Column(
            "source_assessment_id",
            sa.Uuid(as_uuid=True),
            sa.ForeignKey("health_assessments.id", ondelete="SET NULL"),
            nullable=True,
        ),
        sa.Column("severity", sa.String(length=20), nullable=False),
        sa.Column("category", sa.String(length=50), nullable=False),
        sa.Column("message", sa.Text(), nullable=False),
        sa.Column("recommended_action", sa.Text(), nullable=False),
        sa.Column("acknowledged", sa.Boolean(), server_default=sa.false(), nullable=False),
        sa.Column(
            "created_at",
            sa.DateTime(timezone=True),
            server_default=sa.text("CURRENT_TIMESTAMP"),
            nullable=False,
        ),
    )
    op.create_index(op.f("ix_health_alerts_mission_id"), "health_alerts", ["mission_id"], unique=False)
    op.create_index(op.f("ix_health_alerts_crew_member_id"), "health_alerts", ["crew_member_id"], unique=False)
    op.create_index(op.f("ix_health_alerts_severity"), "health_alerts", ["severity"], unique=False)
    op.create_index(op.f("ix_health_alerts_acknowledged"), "health_alerts", ["acknowledged"], unique=False)
    op.create_index(op.f("ix_health_alerts_created_at"), "health_alerts", ["created_at"], unique=False)
    op.create_index("ix_alerts_mission_ack", "health_alerts", ["mission_id", "acknowledged"], unique=False)
    op.create_index("ix_alerts_member_severity", "health_alerts", ["crew_member_id", "severity"], unique=False)

    # 2. notifications
    op.create_table(
        "notifications",
        sa.Column("id", sa.Uuid(as_uuid=True), primary_key=True, nullable=False),
        sa.Column(
            "mission_id",
            sa.Uuid(as_uuid=True),
            sa.ForeignKey("missions.id", ondelete="CASCADE"),
            nullable=False,
        ),
        sa.Column(
            "crew_member_id",
            sa.Uuid(as_uuid=True),
            sa.ForeignKey("crew_members.id", ondelete="CASCADE"),
            nullable=False,
        ),
        sa.Column(
            "alert_id",
            sa.Uuid(as_uuid=True),
            sa.ForeignKey("health_alerts.id", ondelete="CASCADE"),
            nullable=True,
        ),
        sa.Column("title", sa.String(length=255), nullable=False),
        sa.Column("body", sa.Text(), nullable=False),
        sa.Column("channel", sa.String(length=20), server_default="UI", nullable=False),
        sa.Column("is_read", sa.Boolean(), server_default=sa.false(), nullable=False),
        sa.Column(
            "created_at",
            sa.DateTime(timezone=True),
            server_default=sa.text("CURRENT_TIMESTAMP"),
            nullable=False,
        ),
    )
    op.create_index(op.f("ix_notifications_mission_id"), "notifications", ["mission_id"], unique=False)
    op.create_index(op.f("ix_notifications_crew_member_id"), "notifications", ["crew_member_id"], unique=False)
    op.create_index(op.f("ix_notifications_is_read"), "notifications", ["is_read"], unique=False)
    op.create_index(op.f("ix_notifications_created_at"), "notifications", ["created_at"], unique=False)
    op.create_index("ix_notifications_member_read", "notifications", ["crew_member_id", "is_read"], unique=False)
    op.create_index("ix_notifications_mission_read", "notifications", ["mission_id", "is_read"], unique=False)


def downgrade() -> None:
    op.drop_index("ix_notifications_mission_read", table_name="notifications")
    op.drop_index("ix_notifications_member_read", table_name="notifications")
    op.drop_index(op.f("ix_notifications_created_at"), table_name="notifications")
    op.drop_index(op.f("ix_notifications_is_read"), table_name="notifications")
    op.drop_index(op.f("ix_notifications_crew_member_id"), table_name="notifications")
    op.drop_index(op.f("ix_notifications_mission_id"), table_name="notifications")
    op.drop_table("notifications")

    op.drop_index("ix_alerts_member_severity", table_name="health_alerts")
    op.drop_index("ix_alerts_mission_ack", table_name="health_alerts")
    op.drop_index(op.f("ix_health_alerts_created_at"), table_name="health_alerts")
    op.drop_index(op.f("ix_health_alerts_acknowledged"), table_name="health_alerts")
    op.drop_index(op.f("ix_health_alerts_severity"), table_name="health_alerts")
    op.drop_index(op.f("ix_health_alerts_crew_member_id"), table_name="health_alerts")
    op.drop_index(op.f("ix_health_alerts_mission_id"), table_name="health_alerts")
    op.drop_table("health_alerts")

