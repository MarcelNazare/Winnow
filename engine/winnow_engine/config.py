from __future__ import annotations

import json
import os
from pathlib import Path
from typing import Literal

from dotenv import load_dotenv
from pydantic import BaseModel, Field
from pydantic_settings import BaseSettings, SettingsConfigDict

# Load .env from repo root or current working directory if available
for candidate in (Path.cwd() / ".env", Path.cwd().parent / ".env"):
    if candidate.exists():
        load_dotenv(candidate, override=False)
        break


class BrandKitConfig(BaseModel):
    caption_style: Literal["founder", "minimal", "bold"] = "founder"
    accent_color: str = "#d4f47a"
    primary_color: str = "#f5f5f6"
    font_family: str = "Inter"
    font_size: int = 58
    position: Literal["bottom", "center"] = "bottom"


class UserSettings(BaseModel):
    gemini_api_key: str = ""
    gemini_model: str = "gemini-2.5-flash"
    openai_api_key: str = ""
    llm_base_url: str = ""
    llm_provider: Literal["gemini", "openai_compatible"] = "gemini"
    whisper_model: str = "base"
    whisper_device: str = "cpu"
    whisper_compute_type: str = "int8"
    target_clip_count: int = 10
    min_clip_seconds: int = 25
    max_clip_seconds: int = 90
    default_export_dir: str = ""
    brand_kit: BrandKitConfig = Field(default_factory=BrandKitConfig)


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_prefix="WINNOW_", case_sensitive=False, extra="ignore")

    engine_host: str = "127.0.0.1"
    engine_port: int = int(os.getenv("SIDECAR_PORT") or os.getenv("WINNOW_ENGINE_PORT") or "8756")
    engine_log_level: str = "info"
    ffmpeg_path: str | None = os.getenv("FFMPEG_PATH") or None
    data_dir: Path = Path(os.getenv("WINNOW_DATA_DIR") or (Path.home() / ".winnow"))
    models_dir: Path = Path(os.getenv("WINNOW_DATA_DIR") or (Path.home() / ".winnow")) / "models"

    whisper_model: str = os.getenv("WHISPER_MODEL", "base")
    whisper_device: str = os.getenv("WHISPER_DEVICE", "cpu")
    whisper_compute_type: str = os.getenv("WHISPER_COMPUTE_TYPE", "int8")
    gemini_api_key: str = os.getenv("GEMINI_API_KEY", "")
    gemini_model: str = os.getenv("GEMINI_MODEL", "gemini-2.5-flash")

    @property
    def db_path(self) -> Path:
        return self.data_dir / "winnow.db"

    @property
    def projects_dir(self) -> Path:
        return self.data_dir / "projects"

    @property
    def settings_file(self) -> Path:
        return self.data_dir / "settings.json"

    @property
    def ffmpeg(self) -> str:
        from winnow_engine.ffmpeg.locator import find_ffmpeg

        return find_ffmpeg(self.ffmpeg_path)

    @property
    def ffprobe(self) -> str:
        from winnow_engine.ffmpeg.locator import find_ffprobe

        return find_ffprobe(self.ffmpeg_path)

    def ensure_dirs(self) -> None:
        self.data_dir.mkdir(parents=True, exist_ok=True)
        self.models_dir.mkdir(parents=True, exist_ok=True)
        self.projects_dir.mkdir(parents=True, exist_ok=True)

    def load_user_settings(self) -> UserSettings:
        self.ensure_dirs()
        base = UserSettings(
            gemini_api_key=self.gemini_api_key,
            gemini_model=self.gemini_model,
            whisper_model=self.whisper_model,
            whisper_device=self.whisper_device,
            whisper_compute_type=self.whisper_compute_type,
            default_export_dir=str(Path.home() / "Videos" / "Winnow"),
        )
        if self.settings_file.exists():
            try:
                raw = json.loads(self.settings_file.read_text(encoding="utf-8"))
                merged = base.model_dump()
                for k, v in raw.items():
                    if v is not None:
                        if k == "brand_kit" and isinstance(v, dict):
                            merged["brand_kit"] = {**merged["brand_kit"], **v}
                        elif k == "gemini_api_key" and v == "":
                            # Keep env fallback if saved key is empty
                            continue
                        else:
                            merged[k] = v
                return UserSettings.model_validate(merged)
            except Exception:
                return base
        return base

    def save_user_settings(self, user_settings: UserSettings) -> UserSettings:
        self.ensure_dirs()
        self.settings_file.write_text(
            user_settings.model_dump_json(indent=2),
            encoding="utf-8",
        )
        return user_settings


settings = Settings()
