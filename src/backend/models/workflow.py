from __future__ import annotations

from datetime import datetime, timezone
from enum import Enum
from uuid import uuid4

from sqlalchemy import DateTime, Enum as SAEnum, JSON, String
from sqlalchemy.orm import Mapped, mapped_column

from backend.models.base import Base


class WorkflowState(str, Enum):
    PLANNING = "PLANNING"
    GENERATING = "GENERATING"
    ASSEMBLING = "ASSEMBLING"
    PUBLISHED = "PUBLISHED"
    FAILED = "FAILED"


class WorkflowRun(Base):
    __tablename__ = "workflow_runs"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=lambda: str(uuid4()))
    prompt: Mapped[str] = mapped_column(String(1000), nullable=False)
    target_duration_seconds: Mapped[int] = mapped_column(default=60)
    state: Mapped[WorkflowState] = mapped_column(SAEnum(WorkflowState), default=WorkflowState.PLANNING, nullable=False)
    plan_data: Mapped[dict | None] = mapped_column(JSON, nullable=True)
    video_tasks: Mapped[list | None] = mapped_column(JSON, nullable=True)
    output_path: Mapped[str | None] = mapped_column(String(1024), nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc), nullable=False)
    updated_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc), onupdate=lambda: datetime.now(timezone.utc), nullable=False)
