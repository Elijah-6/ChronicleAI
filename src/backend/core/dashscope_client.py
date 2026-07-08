from __future__ import annotations

import json
import os
import re
import time
from dataclasses import dataclass
from pathlib import Path
from typing import Any

import httpx

from backend.core.config import Settings, get_settings
from backend.schemas import NarrativePlanResponse, SceneSpec, VideoTaskResponse


class DashScopeClientError(RuntimeError):
    pass


@dataclass(slots=True)
class DashScopeTaskStatus:
    task_id: str
    status: str
    video_url: str | None = None


class QwenNarrativeClient:
    def __init__(self, settings: Settings | None = None) -> None:
        self.settings = settings or get_settings()
        self._sdk = self._load_sdk()

    def generate_plan(self, prompt: str, target_duration_seconds: int) -> NarrativePlanResponse:
        if self._sdk is None:
            raise DashScopeClientError("DashScope SDK is not installed.")

        messages = [
            {
                "role": "system",
                "content": (
                    "You are a screenplay planner for short drama videos. "
                    "Return strictly valid JSON with keys: prompt, target_duration_seconds, total_duration_seconds, model_name, scenes. "
                    "Each scene must contain scene_id, visual_prompt, narration_script, duration_seconds."
                ),
            },
            {
                "role": "user",
                "content": (
                    f"Create a {target_duration_seconds}-second cinematic short-drama plan for this prompt:\n{prompt}\n"
                    "Make the scene durations add up exactly to the target duration."
                ),
            },
        ]

        response = self._call_generation(messages)
        payload = self._extract_json(response)
        return NarrativePlanResponse.model_validate(payload)

    def _load_sdk(self) -> Any:
        try:
            import dashscope  # type: ignore
        except ImportError:
            return None

        api_key = self.settings.dashscope_api_key or os.getenv("DASHSCOPE_API_KEY")
        if api_key:
            setattr(dashscope, "api_key", api_key)
        return dashscope

    def _call_generation(self, messages: list[dict[str, str]]) -> Any:
        assert self._sdk is not None
        generation = getattr(self._sdk, "Generation", None)
        if generation is None or not hasattr(generation, "call"):
            raise DashScopeClientError("DashScope Generation client is unavailable.")

        response = generation.call(
            model=self.settings.qwen_model,
            messages=messages,
            result_format="message",
        )
        return response

    def _extract_json(self, response: Any) -> dict[str, Any]:
        content = self._extract_message_content(response)
        if isinstance(content, dict):
            return content

        if not isinstance(content, str):
            raise DashScopeClientError("DashScope response did not include text content.")

        match = re.search(r"\{.*\}", content, flags=re.DOTALL)
        if match is None:
            raise DashScopeClientError("DashScope response did not contain JSON.")
        return json.loads(match.group(0))

    def _extract_message_content(self, response: Any) -> Any:
        output = getattr(response, "output", None)
        if output is None:
            return getattr(response, "text", None)

        choices = getattr(output, "choices", None)
        if choices:
            message = getattr(choices[0], "message", None)
            if message is not None:
                return getattr(message, "content", None)
        return getattr(output, "text", None)


class HappyHorseVideoClient:
    def __init__(self, settings: Settings | None = None) -> None:
        self.settings = settings or get_settings()
        self._sdk = self._load_sdk()

    def submit_scene(self, scene: SceneSpec) -> VideoTaskResponse:
        if self._sdk is None:
            raise DashScopeClientError("DashScope SDK is not installed.")

        request_payload = {
            "model": self.settings.video_model,
            "prompt": scene.visual_prompt,
            "result_format": "message",
        }
        response = self._call_video_generation(request_payload)
        task_id = self._extract_task_id(response)
        return VideoTaskResponse(task_id=task_id, status="PENDING", scene_id=scene.scene_id, video_url=None)

    def poll_task(self, task_id: str) -> DashScopeTaskStatus:
        if self._sdk is None:
            raise DashScopeClientError("DashScope SDK is not installed.")

        fetcher = self._resolve_fetcher()
        response = fetcher(task_id=task_id)
        status = self._extract_status(response)
        video_url = self._extract_video_url(response)
        return DashScopeTaskStatus(task_id=task_id, status=status, video_url=video_url)

    def download_video(self, video_url: str, destination: Path) -> Path:
        destination.parent.mkdir(parents=True, exist_ok=True)
        with httpx.stream("GET", video_url, follow_redirects=True, timeout=300.0) as response:
            response.raise_for_status()
            with destination.open("wb") as target:
                for chunk in response.iter_bytes():
                    if chunk:
                        target.write(chunk)
        return destination

    def wait_for_completion(self, task_id: str, destination: Path, timeout_seconds: int = 900, poll_interval_seconds: int = 10) -> Path:
        deadline = time.monotonic() + timeout_seconds
        while time.monotonic() < deadline:
            status = self.poll_task(task_id)
            if status.status.upper() in {"SUCCEEDED", "SUCCESS", "COMPLETED"} and status.video_url:
                return self.download_video(status.video_url, destination)
            if status.status.upper() in {"FAILED", "CANCELLED"}:
                raise DashScopeClientError(f"Video generation task {task_id} ended with status {status.status}.")
            time.sleep(poll_interval_seconds)
        raise DashScopeClientError(f"Timed out waiting for video task {task_id}.")

    def _load_sdk(self) -> Any:
        try:
            import dashscope  # type: ignore
        except ImportError:
            return None

        api_key = self.settings.dashscope_api_key or os.getenv("DASHSCOPE_API_KEY")
        if api_key:
            setattr(dashscope, "api_key", api_key)
        return dashscope

    def _call_video_generation(self, payload: dict[str, Any]) -> Any:
        assert self._sdk is not None
        client = getattr(self._sdk, "VideoSynthesis", None)
        if client is None or not hasattr(client, "call"):
            raise DashScopeClientError("DashScope VideoSynthesis client is unavailable.")
        return client.call(**payload)

    def _resolve_fetcher(self):
        assert self._sdk is not None
        client = getattr(self._sdk, "VideoSynthesis", None)
        if client is None:
            raise DashScopeClientError("DashScope VideoSynthesis client is unavailable.")
        for method_name in ("fetch", "get", "query"):
            method = getattr(client, method_name, None)
            if callable(method):
                return method
        raise DashScopeClientError("DashScope VideoSynthesis client does not expose a task fetcher.")

    def _extract_task_id(self, response: Any) -> str:
        for path in (
            ("output", "task_id"),
            ("output", "taskId"),
            ("task_id",),
            ("request_id",),
            ("output", "id"),
        ):
            value = response
            for attribute in path:
                value = getattr(value, attribute, None)
                if value is None:
                    break
            if value:
                return str(value)
        raise DashScopeClientError("DashScope video response did not include a task id.")

    def _extract_status(self, response: Any) -> str:
        for path in (("output", "task_status"), ("output", "status"), ("task_status",), ("status",)):
            value = response
            for attribute in path:
                value = getattr(value, attribute, None)
                if value is None:
                    break
            if value:
                return str(value)
        return "PENDING"

    def _extract_video_url(self, response: Any) -> str | None:
        candidate_paths = (
            ("output", "video_url"),
            ("output", "url"),
            ("output", "results"),
            ("results",),
        )
        for path in candidate_paths:
            value = response
            for attribute in path:
                value = getattr(value, attribute, None)
                if value is None:
                    break
            if isinstance(value, str):
                return value
            if isinstance(value, list) and value:
                first = value[0]
                if isinstance(first, str):
                    return first
                if hasattr(first, "url"):
                    return getattr(first, "url")
            if hasattr(value, "url"):
                return getattr(value, "url")
        return None
