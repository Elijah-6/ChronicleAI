from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime, timezone
from pathlib import Path
from uuid import UUID, uuid4

from backend.core.config import Settings, get_settings
from backend.core.database import SessionLocal, session_scope
from backend.schemas import NarrativePlanResponse, WorkflowRunResponse, WorkflowState
from backend.services.assembly import MediaAssembler
from backend.services.planner import NarrativePlanner
from backend.services.video import VideoOrchestrator
from backend.repositories.workflow_repository import WorkflowRepository


@dataclass(slots=True)
class WorkflowRecord:
    id: UUID
    prompt: str
    target_duration_seconds: int
    state: WorkflowState = WorkflowState.PLANNING
    plan: NarrativePlanResponse | None = None
    video_tasks: list = field(default_factory=list)
    output_path: str | None = None
    created_at: datetime = field(default_factory=lambda: datetime.now(timezone.utc))
    updated_at: datetime = field(default_factory=lambda: datetime.now(timezone.utc))


class WorkflowSupervisor:
    def __init__(
        self,
        planner: NarrativePlanner | None = None,
        video_orchestrator: VideoOrchestrator | None = None,
        media_assembler: MediaAssembler | None = None,
        settings: Settings | None = None,
    ) -> None:
        self.settings = settings or get_settings()
        self.planner = planner or NarrativePlanner(self.settings)
        self.video_orchestrator = video_orchestrator or VideoOrchestrator(self.settings)
        self.media_assembler = media_assembler or MediaAssembler(self.settings)
        self._workflows: dict[UUID, WorkflowRecord] = {}
        self._use_database = SessionLocal is not None

    @classmethod
    def from_settings(cls, settings: Settings) -> WorkflowSupervisor:
        return cls(settings=settings)

    def create_workflow(self, prompt: str, target_duration_seconds: int) -> WorkflowRunResponse:
        workflow_id = uuid4()
        record = WorkflowRecord(id=workflow_id, prompt=prompt, target_duration_seconds=target_duration_seconds)
        self._workflows[workflow_id] = record
        self._persist(record)
        return self._to_response(record)

    def run_workflow(self, workflow_id: UUID) -> WorkflowRunResponse:
        record = self._require_workflow(workflow_id)
        record.state = WorkflowState.PLANNING
        record.updated_at = datetime.now(timezone.utc)
        self._persist(record)

        plan = self.planner.generate_plan(record.prompt, record.target_duration_seconds)
        record.plan = plan
        record.state = WorkflowState.GENERATING
        record.updated_at = datetime.now(timezone.utc)
        self._persist(record)

        workflow_assets_dir = self.settings.resolved_assets_dir / "workflows" / str(record.id)
        clips_dir = workflow_assets_dir / "clips"
        clips_dir.mkdir(parents=True, exist_ok=True)

        record.video_tasks = []
        clip_paths: list[Path] = []
        for scene in plan.scenes:
            task_response = self.video_orchestrator.submit_task(scene)
            record.video_tasks.append(task_response)
            clip_path = clips_dir / f"scene-{scene.scene_id}.mp4"
            completed_clip = self.video_orchestrator.wait_for_completion(task_response.task_id, clip_path)
            self.video_orchestrator.mark_completed(task_response.task_id, completed_clip)
            clip_paths.append(completed_clip)
            self._persist(record)

        record.state = WorkflowState.ASSEMBLING
        record.updated_at = datetime.now(timezone.utc)
        self._persist(record)

        assembly_response = self.media_assembler.assemble(
            clip_paths=clip_paths,
            output_name=f"{record.id}.mp4",
        )
        record.output_path = assembly_response.output_path
        record.state = WorkflowState.PUBLISHED
        record.updated_at = datetime.now(timezone.utc)
        self._persist(record)
        return self._to_response(record)

    def get_workflow(self, workflow_id: UUID) -> WorkflowRunResponse | None:
        if self._use_database:
            with session_scope() as session:
                repository = WorkflowRepository(session)
                workflow = repository.get(workflow_id)
                if workflow is not None:
                    return repository.to_response(workflow)
        record = self._workflows.get(workflow_id)
        if record is None:
            return None
        return self._to_response(record)

    def plan_workflow(self, workflow_id: UUID) -> WorkflowRunResponse:
        record = self._require_workflow(workflow_id)
        record.plan = self.planner.generate_plan(record.prompt, record.target_duration_seconds)
        record.state = WorkflowState.GENERATING
        record.updated_at = datetime.now(timezone.utc)
        self._persist(record)
        return self._to_response(record)

    def _require_workflow(self, workflow_id: UUID) -> WorkflowRecord:
        record = self._workflows.get(workflow_id)
        if record is None:
            raise KeyError(str(workflow_id))
        return record

    def _to_response(self, record: WorkflowRecord) -> WorkflowRunResponse:
        return WorkflowRunResponse(
            id=str(record.id),
            prompt=record.prompt,
            target_duration_seconds=record.target_duration_seconds,
            state=record.state,
            plan=record.plan,
            video_tasks=record.video_tasks,
            output_path=record.output_path,
            created_at=record.created_at,
            updated_at=record.updated_at,
        )

    def _persist(self, record: WorkflowRecord) -> None:
        if not self._use_database:
            return

        with session_scope() as session:
            repository = WorkflowRepository(session)
            repository.save_record(
                workflow_id=record.id,
                prompt=record.prompt,
                target_duration_seconds=record.target_duration_seconds,
                state=record.state,
                plan=record.plan,
                video_tasks=record.video_tasks,
                output_path=record.output_path,
                created_at=record.created_at,
                updated_at=record.updated_at,
            )
