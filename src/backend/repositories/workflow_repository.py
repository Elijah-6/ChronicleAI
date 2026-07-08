from __future__ import annotations

import json
from dataclasses import dataclass
from datetime import datetime, timezone
from typing import Any
from uuid import UUID

from sqlalchemy.orm import Session

from backend.models.workflow import WorkflowRun as WorkflowRunModel
from backend.models.workflow import WorkflowState as WorkflowStateModel
from backend.schemas import NarrativePlanResponse, WorkflowRunResponse, WorkflowState


def _serialize_plan(plan: NarrativePlanResponse | None) -> dict[str, Any] | None:
    return plan.model_dump(mode="json") if plan is not None else None


def _deserialize_plan(payload: dict[str, Any] | None) -> NarrativePlanResponse | None:
    if payload is None:
        return None
    return NarrativePlanResponse.model_validate(payload)


def _serialize_video_tasks(video_tasks: list[Any]) -> list[dict[str, Any]]:
    serialized_tasks: list[dict[str, Any]] = []
    for task in video_tasks:
        if hasattr(task, "model_dump"):
            serialized_tasks.append(task.model_dump(mode="json"))
        elif isinstance(task, dict):
            serialized_tasks.append(task)
        else:
            serialized_tasks.append(json.loads(json.dumps(task, default=str)))
    return serialized_tasks


def _deserialize_video_tasks(video_tasks: list[dict[str, Any]] | None) -> list[dict[str, Any]]:
    return video_tasks or []


def _schema_state_to_model(state: WorkflowState) -> WorkflowStateModel:
    return WorkflowStateModel[state.value]


def _model_state_to_schema(state: WorkflowStateModel) -> WorkflowState:
    return WorkflowState[state.value]


@dataclass(slots=True)
class WorkflowRepository:
    session: Session

    def create(self, prompt: str, target_duration_seconds: int) -> WorkflowRunModel:
        workflow = WorkflowRunModel(prompt=prompt, target_duration_seconds=target_duration_seconds)
        self.session.add(workflow)
        self.session.flush()
        return workflow

    def get(self, workflow_id: UUID) -> WorkflowRunModel | None:
        return self.session.get(WorkflowRunModel, str(workflow_id))

    def save_workflow(self, record: WorkflowRunResponse, plan: NarrativePlanResponse | None, video_tasks: list[Any]) -> WorkflowRunModel:
        workflow = self.session.get(WorkflowRunModel, record.id)
        if workflow is None:
            workflow = WorkflowRunModel(id=record.id, prompt=record.prompt, target_duration_seconds=record.target_duration_seconds)
            self.session.add(workflow)

        workflow.prompt = record.prompt
        workflow.target_duration_seconds = record.target_duration_seconds
        workflow.state = _schema_state_to_model(record.state)
        workflow.plan_data = _serialize_plan(plan)
        workflow.video_tasks = _serialize_video_tasks(video_tasks)
        workflow.output_path = record.output_path
        workflow.created_at = record.created_at
        workflow.updated_at = record.updated_at
        self.session.flush()
        return workflow

    def save_record(self, workflow_id: UUID, prompt: str, target_duration_seconds: int, state: WorkflowState, plan: NarrativePlanResponse | None, video_tasks: list[Any], output_path: str | None, created_at: datetime, updated_at: datetime) -> WorkflowRunModel:
        workflow = self.session.get(WorkflowRunModel, str(workflow_id))
        if workflow is None:
            workflow = WorkflowRunModel(id=str(workflow_id), prompt=prompt, target_duration_seconds=target_duration_seconds)
            self.session.add(workflow)

        workflow.prompt = prompt
        workflow.target_duration_seconds = target_duration_seconds
        workflow.state = _schema_state_to_model(state)
        workflow.plan_data = _serialize_plan(plan)
        workflow.video_tasks = _serialize_video_tasks(video_tasks)
        workflow.output_path = output_path
        workflow.created_at = created_at
        workflow.updated_at = updated_at
        self.session.flush()
        return workflow

    def to_response(self, workflow: WorkflowRunModel) -> WorkflowRunResponse:
        return WorkflowRunResponse(
            id=workflow.id,
            prompt=workflow.prompt,
            target_duration_seconds=workflow.target_duration_seconds,
            state=_model_state_to_schema(workflow.state),
            plan=_deserialize_plan(workflow.plan_data),
            video_tasks=_deserialize_video_tasks(workflow.video_tasks),
            output_path=workflow.output_path,
            created_at=workflow.created_at,
            updated_at=workflow.updated_at,
        )
