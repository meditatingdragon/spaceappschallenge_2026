"""006 create telemetry and actigraphy tables

Revision ID: 006
Revises: 005
Create Date: 2026-11-14 22:00:00.000000

"""
from __future__ import annotations
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa

# revision identifiers, used by Alembic.
revision: str = "006"
down_revision: Union[str, None] = "005"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    # 1. Create actigraphy_telemetry table
    op.create_table(
        "actigraphy_telemetry",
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
        sa.Column("timestamp_met", sa.Float(), nullable=False),
        sa.Column("recorded_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("sampling_interval_min", sa.Integer(), server_default="15", nullable=False),
        sa.Column("activity_count", sa.Integer(), nullable=False),
        sa.Column("estimated_state", sa.String(length=20), nullable=False),
        sa.Column("heart_rate_bpm", sa.Integer(), nullable=True),
        sa.Column("heart_rate_variability_ms", sa.Float(), nullable=True),
        sa.Column("skin_temperature_celsius", sa.Float(), nullable=True),
        sa.Column("micro_arousal_detected", sa.Boolean(), server_default=sa.text("false"), nullable=False),
        sa.Column("sync_status", sa.String(length=20), server_default="ONLINE", nullable=False),
    )
    op.create_index(op.f("ix_actigraphy_telemetry_crew_member_id"), "actigraphy_telemetry", ["crew_member_id"])
    op.create_index(op.f("ix_actigraphy_telemetry_mission_id"), "actigraphy_telemetry", ["mission_id"])
    op.create_index("ix_actigraphy_member_met", "actigraphy_telemetry", ["crew_member_id", "timestamp_met"])
    op.create_index("ix_actigraphy_mission_met", "actigraphy_telemetry", ["mission_id", "timestamp_met"])
    op.create_index("ix_actigraphy_recorded_at", "actigraphy_telemetry", ["recorded_at"])

    # 2. Create sleep_epoch_summaries table
    op.create_table(
        "sleep_epoch_summaries",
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
        sa.Column("sleep_window_start_met", sa.Float(), nullable=False),
        sa.Column("sleep_window_end_met", sa.Float(), nullable=False),
        sa.Column("total_sleep_hours", sa.Float(), nullable=False),
        sa.Column("nrem_hours", sa.Float(), nullable=False),
        sa.Column("rem_hours", sa.Float(), nullable=False),
        sa.Column("efficiency_percentage", sa.Float(), nullable=False),
        sa.Column("latency_to_sleep_min", sa.Integer(), nullable=False),
        sa.Column("total_micro_arousals", sa.Integer(), nullable=False),
        sa.Column("circadian_phase_shift_hours", sa.Float(), server_default="0.0", nullable=False),
        sa.Column(
            "created_at",
            sa.DateTime(timezone=True),
            server_default=sa.text("CURRENT_TIMESTAMP"),
            nullable=False,
        ),
    )
    op.create_index(op.f("ix_sleep_epoch_summaries_crew_member_id"), "sleep_epoch_summaries", ["crew_member_id"])
    op.create_index(op.f("ix_sleep_epoch_summaries_mission_id"), "sleep_epoch_summaries", ["mission_id"])
    op.create_index("ix_sleep_epoch_member_window", "sleep_epoch_summaries", ["crew_member_id", "sleep_window_end_met"])


def downgrade() -> None:
    # Drop sleep_epoch_summaries
    op.drop_index("ix_sleep_epoch_member_window", table_name="sleep_epoch_summaries")
    op.drop_index(op.f("ix_sleep_epoch_summaries_mission_id"), table_name="sleep_epoch_summaries")
    op.drop_index(op.f("ix_sleep_epoch_summaries_crew_member_id"), table_name="sleep_epoch_summaries")
    op.drop_table("sleep_epoch_summaries")

    # Drop actigraphy_telemetry
    op.drop_index("ix_actigraphy_recorded_at", table_name="actigraphy_telemetry")
    op.drop_index("ix_actigraphy_mission_met", table_name="actigraphy_telemetry")
    op.drop_index("ix_actigraphy_member_met", table_name="actigraphy_telemetry")
    op.drop_index(op.f("ix_actigraphy_telemetry_mission_id"), table_name="actigraphy_telemetry")
    op.drop_index(op.f("ix_actigraphy_telemetry_crew_member_id"), table_name="actigraphy_telemetry")
    op.drop_table("actigraphy_telemetry")
