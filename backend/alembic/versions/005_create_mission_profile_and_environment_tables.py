"""005 create mission profile and environment tables

Revision ID: 005
Revises: 004
Create Date: 2026-11-14 14:30:00.000000

"""
from __future__ import annotations
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects import postgresql

# revision identifiers, used by Alembic.
revision: str = "005"
down_revision: Union[str, None] = "004"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None

json_type = sa.JSON().with_variant(postgresql.JSONB, "postgresql")


def upgrade() -> None:
    # 1. Alter missions table: add duration_hours
    op.add_column("missions", sa.Column("duration_hours", sa.Integer(), nullable=True))
    op.execute("UPDATE missions SET duration_hours = duration_days * 24 WHERE duration_hours IS NULL")

    # 2. Create mission_profiles table
    op.create_table(
        "mission_profiles",
        sa.Column("id", sa.Uuid(as_uuid=True), primary_key=True, nullable=False),
        sa.Column(
            "mission_id",
            sa.Uuid(as_uuid=True),
            sa.ForeignKey("missions.id", ondelete="CASCADE"),
            nullable=False,
            unique=True,
        ),
        sa.Column("eclss_description", sa.Text(), nullable=False),
        sa.Column("mission_locations", json_type, nullable=False),
        sa.Column("cabin_nominal_pressure_kpa", sa.Float(), server_default="101.3", nullable=False),
        sa.Column("o2_percentage", sa.Float(), server_default="21.0", nullable=False),
        sa.Column("co2_partial_pressure_mmhg", sa.Float(), server_default="2.5", nullable=False),
        sa.Column("cabin_temperature_celsius", sa.Float(), server_default="21.0", nullable=False),
        sa.Column("relative_humidity_percentage", sa.Float(), server_default="45.0", nullable=False),
        sa.Column(
            "created_at",
            sa.DateTime(timezone=True),
            server_default=sa.text("CURRENT_TIMESTAMP"),
            nullable=False,
        ),
        sa.Column(
            "updated_at",
            sa.DateTime(timezone=True),
            server_default=sa.text("CURRENT_TIMESTAMP"),
            nullable=False,
        ),
    )
    op.create_index(op.f("ix_mission_profiles_mission_id"), "mission_profiles", ["mission_id"], unique=True)

    # 3. Create space_environments table
    op.create_table(
        "space_environments",
        sa.Column("id", sa.Uuid(as_uuid=True), primary_key=True, nullable=False),
        sa.Column(
            "profile_id",
            sa.Uuid(as_uuid=True),
            sa.ForeignKey("mission_profiles.id", ondelete="CASCADE"),
            nullable=False,
            unique=True,
        ),
        sa.Column("surface_location_lat", sa.Float(), nullable=True),
        sa.Column("surface_location_lon", sa.Float(), nullable=True),
        sa.Column("surface_location_name", sa.String(length=150), nullable=False),
        sa.Column("surface_temperature_kelvin", sa.Float(), nullable=False),
        sa.Column("temperature_gradient_k_per_hr", sa.Float(), nullable=False),
        sa.Column("micrometeoroid_flux", sa.Float(), nullable=False),
        sa.Column("dust_particulate_index", sa.Float(), nullable=False),
        sa.Column("cosmic_radiation_gcr_msv_day", sa.Float(), nullable=False),
        sa.Column("gravity_profile_g", sa.Float(), nullable=False),
        sa.Column(
            "created_at",
            sa.DateTime(timezone=True),
            server_default=sa.text("CURRENT_TIMESTAMP"),
            nullable=False,
        ),
    )
    op.create_index(op.f("ix_space_environments_profile_id"), "space_environments", ["profile_id"], unique=True)

    # 4. Create mission_tasks table
    op.create_table(
        "mission_tasks",
        sa.Column("id", sa.Uuid(as_uuid=True), primary_key=True, nullable=False),
        sa.Column(
            "profile_id",
            sa.Uuid(as_uuid=True),
            sa.ForeignKey("mission_profiles.id", ondelete="CASCADE"),
            nullable=False,
        ),
        sa.Column("task_id", sa.String(length=32), nullable=False),
        sa.Column("title", sa.String(length=150), nullable=False),
        sa.Column("description", sa.Text(), nullable=True),
        sa.Column("priority", sa.String(length=20), server_default="MEDIUM", nullable=False),
        sa.Column("estimated_duration_hours", sa.Float(), nullable=False),
        sa.Column("assigned_roles", json_type, nullable=False),
        sa.Column("phase", sa.String(length=64), nullable=False),
        sa.Column("order_index", sa.Integer(), server_default="0", nullable=False),
        sa.Column(
            "created_at",
            sa.DateTime(timezone=True),
            server_default=sa.text("CURRENT_TIMESTAMP"),
            nullable=False,
        ),
    )
    op.create_index(op.f("ix_mission_tasks_profile_id"), "mission_tasks", ["profile_id"], unique=False)

    # 5. Create schedule_events table
    op.create_table(
        "schedule_events",
        sa.Column("id", sa.Uuid(as_uuid=True), primary_key=True, nullable=False),
        sa.Column(
            "profile_id",
            sa.Uuid(as_uuid=True),
            sa.ForeignKey("mission_profiles.id", ondelete="CASCADE"),
            nullable=False,
        ),
        sa.Column("event_id", sa.String(length=32), nullable=False),
        sa.Column("title", sa.String(length=150), nullable=False),
        sa.Column("description", sa.Text(), nullable=True),
        sa.Column("event_type", sa.String(length=32), nullable=False),
        sa.Column("severity_risk_level", sa.String(length=20), server_default="ROUTINE", nullable=False),
        sa.Column("scheduled_met_hours", sa.Float(), nullable=False),
        sa.Column("estimated_duration_hours", sa.Float(), nullable=False),
        sa.Column("requires_pre_objective_screening", sa.Boolean(), server_default=sa.text("false"), nullable=False),
        sa.Column("pre_screening_lead_time_hours", sa.Float(), server_default="24.0", nullable=False),
        sa.Column(
            "created_at",
            sa.DateTime(timezone=True),
            server_default=sa.text("CURRENT_TIMESTAMP"),
            nullable=False,
        ),
    )
    op.create_index(op.f("ix_schedule_events_profile_id"), "schedule_events", ["profile_id"], unique=False)


def downgrade() -> None:
    op.drop_index(op.f("ix_schedule_events_profile_id"), table_name="schedule_events")
    op.drop_table("schedule_events")
    op.drop_index(op.f("ix_mission_tasks_profile_id"), table_name="mission_tasks")
    op.drop_table("mission_tasks")
    op.drop_index(op.f("ix_space_environments_profile_id"), table_name="space_environments")
    op.drop_table("space_environments")
    op.drop_index(op.f("ix_mission_profiles_mission_id"), table_name="mission_profiles")
    op.drop_table("mission_profiles")
    with op.batch_alter_table("missions") as batch_op:
        batch_op.drop_column("duration_hours")
