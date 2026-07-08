from __future__ import annotations

from datetime import datetime
from enum import Enum

from pydantic import BaseModel, Field


class WorkflowState(str, Enum):
    PLANNING = "PLANNING"
    GENERATING = "GENERATING"
    ASSEMBLING = "ASSEMBLING"
    PUBLISHED = "PUBLISHED"
    FAILED = "FAILED"


class SceneSpec(BaseModel):
    scene_id: int = Field(ge=1)
    visual_prompt: str
    narration_script: str
    duration_seconds: int = Field(ge=1)


class NarrativePlanRequest(BaseModel):
    prompt: str = Field(min_length=3)
    target_duration_seconds: int = Field(default=60, ge=5, le=600)


class NarrativePlanResponse(BaseModel):
    prompt: str
    target_duration_seconds: int
    total_duration_seconds: int
    model_name: str
    scenes: list[SceneSpec]


class VideoTaskRequest(BaseModel):
    scene: SceneSpec
    reference_image_url: str | None = None


class VideoTaskResponse(BaseModel):
    task_id: str
    status: str
    scene_id: int
    video_url: str | None = None


class AssemblyRequest(BaseModel):
    clips: list[str]
    output_name: str | None = None
    subtitles: list[str] | None = None
    background_music_path: str | None = None


class AssemblyResponse(BaseModel):
    output_path: str
    command: list[str] | None = None


class WorkflowCreateRequest(BaseModel):
    prompt: str = Field(min_length=3)
    target_duration_seconds: int = Field(default=60, ge=5, le=600)


class WorkflowRunResponse(BaseModel):
    id: str
    prompt: str
    target_duration_seconds: int
    state: WorkflowState
    plan: NarrativePlanResponse | None = None
    video_tasks: list[VideoTaskResponse] = Field(default_factory=list)
    output_path: str | None = None
    created_at: datetime
    updated_at: datetime


class HealthResponse(BaseModel):
    status: str
    app_name: str
    environment: str
    assets_dir: str
