"""008 add mission met fields

Revision ID: 008
Revises: 007
Create Date: 2026-11-14 22:45:00.000000

"""
from __future__ import annotations
from typing import Sequence, Union
from alembic import op
import sqlalchemy as sa

revision: str = "008"
down_revision: Union[str, None] = "007"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.add_column("missions", sa.Column("launch_time", sa.DateTime(timezone=True), nullable=True))
    op.add_column("missions", sa.Column("end_time", sa.DateTime(timezone=True), nullable=True))
    op.add_column("missions", sa.Column("simulated_met_seconds", sa.Integer(), nullable=True))

    # Backfill MET anchor data for existing active simulation missions (e.g. Artemis from 007)
    op.execute(
        sa.text("""
            UPDATE missions
            SET 
                simulated_met_seconds = 482590,
                launch_time = COALESCE(launch_time, NOW() - INTERVAL '482590 seconds')
            WHERE status = 'ACTIVE' AND simulated_met_seconds IS NULL
        """)
    )


def downgrade() -> None:
    op.drop_column("missions", "simulated_met_seconds")
    op.drop_column("missions", "end_time")
    op.drop_column("missions", "launch_time")
