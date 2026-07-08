from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime, timezone
from pathlib import Path
from uuid import uuid4

from backend.core.config import Settings, get_settings
from backend.core.dashscope_client import HappyHorseVideoClient
from backend.schemas import SceneSpec, VideoTaskResponse


@dataclass(slots=True)
class VideoTaskRecord:
    task_id: str
    scene: SceneSpec
    reference_image_url: str | None = None
    status: str = "queued"
    created_at: datetime = field(default_factory=lambda: datetime.now(timezone.utc))
    video_path: Path | None = None


class VideoOrchestrator:
    def __init__(self, settings: Settings | None = None) -> None:
        self.settings = settings or get_settings()
        self._tasks: dict[str, VideoTaskRecord] = {}
        self.client = HappyHorseVideoClient(self.settings)

    def submit_task(self, scene: SceneSpec, reference_image_url: str | None = None) -> VideoTaskResponse:
        try:
            response = self.client.submit_scene(scene)
        except Exception:
            task_id = str(uuid4())
            self._tasks[task_id] = VideoTaskRecord(
                task_id=task_id,
                scene=scene,
                reference_image_url=reference_image_url,
                status="queued",
            )
            return VideoTaskResponse(task_id=task_id, status="queued", scene_id=scene.scene_id, video_url=None)

        self._tasks[response.task_id] = VideoTaskRecord(
            task_id=response.task_id,
            scene=scene,
            reference_image_url=reference_image_url,
            status=response.status.lower(),
        )
        return response

    def wait_for_completion(self, task_id: str, destination: Path, timeout_seconds: int = 900, poll_interval_seconds: int = 10) -> Path:
        return self.client.wait_for_completion(task_id, destination, timeout_seconds=timeout_seconds, poll_interval_seconds=poll_interval_seconds)

    def get_task(self, task_id: str) -> VideoTaskRecord | None:
        return self._tasks.get(task_id)

    def mark_completed(self, task_id: str, video_path: Path) -> VideoTaskResponse:
        task = self._tasks.get(task_id)
        if task is None:
            raise KeyError(task_id)
        task.status = "completed"
        task.video_path = video_path
        return VideoTaskResponse(task_id=task_id, status=task.status, scene_id=task.scene.scene_id, video_url=str(video_path))
