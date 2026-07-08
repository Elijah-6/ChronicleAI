"""create workflow runs table

Revision ID: 0001_create_workflow_runs
Revises:
Create Date: 2026-07-08 00:00:00.000000
"""

from __future__ import annotations

from alembic import op
import sqlalchemy as sa


revision = "0001_create_workflow_runs"
down_revision = None
branch_labels = None
depends_on = None


workflow_state_enum = sa.Enum("PLANNING", "GENERATING", "ASSEMBLING", "PUBLISHED", "FAILED", name="workflowstate")


def upgrade() -> None:
    workflow_state_enum.create(op.get_bind(), checkfirst=True)
    op.create_table(
        "workflow_runs",
        sa.Column("id", sa.String(length=36), primary_key=True, nullable=False),
        sa.Column("prompt", sa.String(length=1000), nullable=False),
        sa.Column("target_duration_seconds", sa.Integer(), nullable=False, server_default="60"),
        sa.Column("state", workflow_state_enum, nullable=False, server_default="PLANNING"),
        sa.Column("plan_data", sa.JSON(), nullable=True),
        sa.Column("video_tasks", sa.JSON(), nullable=True),
        sa.Column("output_path", sa.String(length=1024), nullable=True),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), nullable=False),
    )


def downgrade() -> None:
    op.drop_table("workflow_runs")
    workflow_state_enum.drop(op.get_bind(), checkfirst=True)
