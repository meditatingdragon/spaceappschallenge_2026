"""004 create assistant turns table

Revision ID: 004
Revises: 003
Create Date: 2026-11-14 12:15:00.000000

"""
from __future__ import annotations
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects import postgresql

# revision identifiers, used by Alembic.
revision: str = "004"
down_revision: Union[str, None] = "003"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None

json_type = sa.JSON().with_variant(postgresql.JSONB, "postgresql")


def upgrade() -> None:
    op.create_table(
        "assistant_turns",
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
        sa.Column("role", sa.String(length=20), nullable=False),
        sa.Column("transcript", sa.Text(), nullable=False),
        sa.Column("tool_actions", json_type, nullable=False),
        sa.Column(
            "created_at",
            sa.DateTime(timezone=True),
            server_default=sa.text("CURRENT_TIMESTAMP"),
            nullable=False,
        ),
    )
    op.create_index(op.f("ix_assistant_turns_mission_id"), "assistant_turns", ["mission_id"], unique=False)
    op.create_index(op.f("ix_assistant_turns_crew_member_id"), "assistant_turns", ["crew_member_id"], unique=False)
    op.create_index(op.f("ix_assistant_turns_created_at"), "assistant_turns", ["created_at"], unique=False)
    op.create_index("ix_turns_member_date", "assistant_turns", ["crew_member_id", "created_at"], unique=False)


def downgrade() -> None:
    op.drop_index("ix_turns_member_date", table_name="assistant_turns")
    op.drop_index(op.f("ix_assistant_turns_created_at"), table_name="assistant_turns")
    op.drop_index(op.f("ix_assistant_turns_crew_member_id"), table_name="assistant_turns")
    op.drop_index(op.f("ix_assistant_turns_mission_id"), table_name="assistant_turns")
    op.drop_table("assistant_turns")

