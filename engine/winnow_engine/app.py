from __future__ import annotations
from contextlib import asynccontextmanager
from typing import AsyncIterator
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from winnow_engine import __version__
from winnow_engine.api import routes_health
from winnow_engine.config import settings
from winnow_engine.logging import configure

@asynccontextmanager
async def lifespan(_app: FastAPI) -> AsyncIterator[None]:
    configure(settings.engine_log_level)
    print(f"[winnow-engine] ready on http://{settings.engine_host}:{settings.engine_port}")
    yield
    print("[winnow-engine] shutting down")

def create_app() -> FastAPI:
    app = FastAPI(title="Winnow Engine", version=__version__, lifespan=lifespan)
    app.add_middleware(
        CORSMiddleware,
        allow_origins=[
            "http://127.0.0.1:1420", "http://localhost:1420",
            "tauri://localhost", "https://tauri.localhost",
        ],
        allow_methods=["*"],
        allow_headers=["*"],
    )
    app.include_router(routes_health.router, prefix="/api")
    return app

app = create_app()