from __future__ import annotations

from math import ceil
from textwrap import shorten

from backend.core.config import Settings, get_settings
from backend.core.dashscope_client import DashScopeClientError, QwenNarrativeClient
from backend.schemas import NarrativePlanResponse, SceneSpec


class NarrativePlanner:
    def __init__(self, settings: Settings | None = None) -> None:
        self.settings = settings or get_settings()
        self.client = QwenNarrativeClient(self.settings)

    def generate_plan(self, prompt: str, target_duration_seconds: int) -> NarrativePlanResponse:
        try:
            return self.client.generate_plan(prompt, target_duration_seconds)
        except DashScopeClientError:
            return self._fallback_plan(prompt, target_duration_seconds)

    def _fallback_plan(self, prompt: str, target_duration_seconds: int) -> NarrativePlanResponse:
        scene_count = max(3, min(6, ceil(target_duration_seconds / max(self.settings.default_scene_duration, 1))))
        base_duration = max(1, target_duration_seconds // scene_count)
        remainder = target_duration_seconds - (base_duration * scene_count)
        scenes: list[SceneSpec] = []
        prompt_fragments = [fragment.strip() for fragment in prompt.replace(";", ".").split(".") if fragment.strip()]

        for index in range(scene_count):
            scene_duration = base_duration + (1 if index < remainder else 0)
            fragment = prompt_fragments[index % len(prompt_fragments)] if prompt_fragments else prompt
            scenes.append(
                SceneSpec(
                    scene_id=index + 1,
                    visual_prompt=f"Cinematic scene {index + 1}: {shorten(fragment, width=140, placeholder='...')}",
                    narration_script=f"Scene {index + 1} advances the story of {shorten(prompt, width=180, placeholder='...')}",
                    duration_seconds=scene_duration,
                )
            )

        return NarrativePlanResponse(
            prompt=prompt,
            target_duration_seconds=target_duration_seconds,
            total_duration_seconds=sum(scene.duration_seconds for scene in scenes),
            model_name=self.settings.qwen_model,
            scenes=scenes,
        )
