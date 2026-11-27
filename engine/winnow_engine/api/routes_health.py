from __future__ import annotations
import platform, sys
from time import time
from fastapi import APIRouter
from pydantic import BaseModel
from winnow_engine import __version__
from winnow_engine.config import settings

router = APIRouter(tags=["health"])
_STARTED_AT = time()

class HealthResponse(BaseModel):
    status: str
    version: str
    uptime_seconds: float
    python: str
    platform: str
    ffmpeg: str
    data_dir: str

@router.get("/health", response_model=HealthResponse)
def health() -> HealthResponse:
    return HealthResponse(
        status="ok",
        version=__version__,
        uptime_seconds=round(time() - _STARTED_AT, 3),
        python=sys.version.split()[0],
        platform=f"{platform.system().lower()}-{platform.machine()}",
        ffmpeg=settings.ffmpeg,
        data_dir=str(settings.data_dir),
    )

@router.get("/version")
def version() -> dict[str, str]:
    return {"version": __version__}