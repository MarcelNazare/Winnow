from __future__ import annotations

import asyncio
from contextlib import asynccontextmanager
from typing import AsyncIterator

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from winnow_engine import __version__
from winnow_engine.api import (
    routes_health,
    routes_probe,
    routes_render,
    routes_select,
    routes_transcribe,
    ws_jobs,
)
from winnow_engine.config import settings
from winnow_engine.db import get_db
from winnow_engine.logging import configure


@asynccontextmanager
async def lifespan(_app: FastAPI) -> AsyncIterator[None]:
    configure(settings.engine_log_level)
    settings.ensure_dirs()
    get_db()

    # Install a loop-level exception handler AFTER configure() runs, so logging
    # reconfiguration cannot override it. This silences the harmless Windows
    # ProactorEventLoop ConnectionResetError tracebacks that print whenever
    # the Tauri frontend's WebSocket client disconnects (window close, refresh,
    # reconnect). The pipeline is unaffected either way — this is purely noise.
    _loop = asyncio.get_running_loop()

    def _quiet_connection_reset(loop, context):
        exc = context.get("exception")
        if isinstance(exc, (ConnectionResetError, ConnectionAbortedError)):
            return
        loop.default_exception_handler(context)

    _loop.set_exception_handler(_quiet_connection_reset)

    print(
        f"[winnow-engine] ready on http://{settings.engine_host}:{settings.engine_port}",
        flush=True,
    )
    yield
    print("[winnow-engine] shutting down", flush=True)


def create_app() -> FastAPI:
    app = FastAPI(title="Winnow Engine", version=__version__, lifespan=lifespan)
    app.add_middleware(
        CORSMiddleware,
        allow_origins=[
            "http://127.0.0.1:1420",
            "http://localhost:1420",
            "tauri://localhost",
            "http://tauri.localhost",
            "https://tauri.localhost",
        ],
        allow_methods=["*"],
        allow_headers=["*"],
    )
    app.include_router(routes_health.router, prefix="/api")
    app.include_router(routes_probe.router, prefix="/api")
    app.include_router(routes_transcribe.router, prefix="/api")
    app.include_router(routes_select.router, prefix="/api")
    app.include_router(routes_render.router, prefix="/api")
    app.include_router(ws_jobs.router, prefix="/api")
    return app


app = create_app()
