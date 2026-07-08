from __future__ import annotations

from functools import lru_cache
from pathlib import Path

from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8", extra="ignore")

    app_name: str = "ChronicleAI"
    api_prefix: str = "/api/v1"
    environment: str = Field(default="development", alias="ENVIRONMENT")
    database_url: str | None = Field(default=None, alias="DATABASE_URL")
    assets_dir: Path = Field(default=Path("assets"), alias="ASSETS_DIR")
    dashscope_api_key: str | None = Field(default=None, alias="DASHSCOPE_API_KEY")
    qwen_model: str = "qwen3.7-max"
    video_model: str = "happyhorse-1.1-t2v"
    default_scene_duration: int = 8

    @property
    def resolved_assets_dir(self) -> Path:
        assets_dir = self.assets_dir
        if not assets_dir.is_absolute():
            assets_dir = Path.cwd() / assets_dir
        return assets_dir


@lru_cache(maxsize=1)
def get_settings() -> Settings:
    return Settings()
