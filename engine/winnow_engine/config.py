from __future__ import annotations
from pathlib import Path
from pydantic_settings import BaseSettings, SettingsConfigDict

class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_prefix="WINNOW_", case_sensitive=False)

    engine_host: str = "127.0.0.1"
    engine_port: int = 8756
    engine_log_level: str = "info"
    ffmpeg_path: str | None = None
    data_dir: Path = Path.home() / ".winnow"
    models_dir: Path = Path.home() / ".winnow" / "models"

    @property
    def ffmpeg(self) -> str:
        return self.ffmpeg_path or "ffmpeg"

    @property
    def ffprobe(self) -> str:
        if self.ffmpeg_path:
            p = Path(self.ffmpeg_path)
            name = "ffprobe.exe" if p.suffix.lower() == ".exe" else "ffprobe"
            return str(p.with_name(name))
        return "ffprobe"

settings = Settings()