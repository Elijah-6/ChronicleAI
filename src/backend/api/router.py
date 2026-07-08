from __future__ import annotations

from pathlib import Path
from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, Request, status

from backend.schemas import (
    AssemblyRequest,
    AssemblyResponse,
    HealthResponse,
    NarrativePlanRequest,
    NarrativePlanResponse,
    VideoTaskRequest,
    VideoTaskResponse,
    WorkflowCreateRequest,
    WorkflowRunResponse,
)
from backend.services.assembly import MediaAssembler
from backend.services.planner import NarrativePlanner
from backend.services.video import VideoOrchestrator
from backend.services.workflow import WorkflowSupervisor

api_router = APIRouter()


def get_workflow_supervisor(request: Request) -> WorkflowSupervisor:
    supervisor = getattr(request.app.state, "workflow_supervisor", None)
    if supervisor is None:
        raise HTTPException(status_code=status.HTTP_503_SERVICE_UNAVAILABLE, detail="Workflow supervisor is not ready.")
    return supervisor


def get_narrative_planner(request: Request) -> NarrativePlanner:
    return get_workflow_supervisor(request).planner


def get_video_orchestrator(request: Request) -> VideoOrchestrator:
    return get_workflow_supervisor(request).video_orchestrator


def get_media_assembler(request: Request) -> MediaAssembler:
    return get_workflow_supervisor(request).media_assembler


@api_router.get("/health", response_model=HealthResponse)
def health(request: Request) -> HealthResponse:
    settings = request.app.state.settings
    return HealthResponse(
        status="ok",
        app_name=settings.app_name,
        environment=settings.environment,
        assets_dir=str(settings.resolved_assets_dir),
    )


@api_router.post("/narrative/plan", response_model=NarrativePlanResponse)
def create_narrative_plan(
    payload: NarrativePlanRequest,
    planner: NarrativePlanner = Depends(get_narrative_planner),
) -> NarrativePlanResponse:
    return planner.generate_plan(payload.prompt, payload.target_duration_seconds)


@api_router.post("/video/tasks", response_model=VideoTaskResponse)
def create_video_task(
    payload: VideoTaskRequest,
    orchestrator: VideoOrchestrator = Depends(get_video_orchestrator),
) -> VideoTaskResponse:
    return orchestrator.submit_task(payload.scene, payload.reference_image_url)


@api_router.post("/media/assemble", response_model=AssemblyResponse)
def assemble_media(
    payload: AssemblyRequest,
    assembler: MediaAssembler = Depends(get_media_assembler),
) -> AssemblyResponse:
    clip_paths = [Path(clip) for clip in payload.clips]
    background_music = Path(payload.background_music_path) if payload.background_music_path else None
    return assembler.assemble(
        clip_paths=clip_paths,
        output_name=payload.output_name,
        subtitles=payload.subtitles,
        background_music=background_music,
    )


@api_router.post("/workflows", response_model=WorkflowRunResponse)
def create_workflow(
    payload: WorkflowCreateRequest,
    supervisor: WorkflowSupervisor = Depends(get_workflow_supervisor),
) -> WorkflowRunResponse:
    return supervisor.create_workflow(payload.prompt, payload.target_duration_seconds)


@api_router.post("/workflows/{workflow_id}/run", response_model=WorkflowRunResponse)
def run_workflow(
    workflow_id: UUID,
    supervisor: WorkflowSupervisor = Depends(get_workflow_supervisor),
) -> WorkflowRunResponse:
    try:
        return supervisor.run_workflow(workflow_id)
    except KeyError as exc:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Workflow not found.") from exc


@api_router.get("/workflows/{workflow_id}", response_model=WorkflowRunResponse)
def get_workflow(
    workflow_id: UUID,
    supervisor: WorkflowSupervisor = Depends(get_workflow_supervisor),
) -> WorkflowRunResponse:
    workflow = supervisor.get_workflow(workflow_id)
    if workflow is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Workflow not found.")
    return workflow
