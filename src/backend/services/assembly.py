from __future__ import annotations

import shutil
import subprocess
from pathlib import Path
from typing import Sequence
from uuid import uuid4

from backend.core.config import Settings, get_settings
from backend.schemas import AssemblyResponse


class MediaAssembler:
    def __init__(self, settings: Settings | None = None) -> None:
        self.settings = settings or get_settings()

    def build_command(
        self,
        clip_paths: Sequence[Path],
        output_path: Path,
        subtitles: list[str] | None = None,
        background_music: Path | None = None,
    ) -> list[str]:
        command = ["ffmpeg", "-y"]
        for clip_path in clip_paths:
            command.extend(["-i", str(clip_path)])
        if background_music is not None:
            command.extend(["-i", str(background_music)])
        command.extend(["-filter_complex", f"concat=n={len(clip_paths)}:v=1:a=1[outv][outa]", "-map", "[outv]", "-map", "[outa]", str(output_path)])
        return command

    def assemble(
        self,
        clip_paths: Sequence[Path],
        output_name: str | None = None,
        subtitles: list[str] | None = None,
        background_music: Path | None = None,
    ) -> AssemblyResponse:
        if not clip_paths:
            raise ValueError("At least one clip is required for assembly.")

        output_dir = self.settings.resolved_assets_dir / "assembled"
        output_dir.mkdir(parents=True, exist_ok=True)
        output_path = output_dir / (output_name or f"chronicleai-{uuid4().hex}.mp4")

        if shutil.which("ffmpeg") is None:
            raise RuntimeError("ffmpeg is required to assemble media clips.")

        command = self.build_command(clip_paths, output_path, subtitles=subtitles, background_music=background_music)
        subprocess.run(command, check=True)
        return AssemblyResponse(output_path=str(output_path), command=command)
