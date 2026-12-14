from __future__ import annotations

import logging
import os
import sys

import uvicorn

# Direct import of the app factory — PyInstaller follows this at analysis time,
# so winnow_engine.app (and everything it imports) gets bundled into the frozen
# sidecar. Passing the string "winnow_engine.app:app" to uvicorn.run() would
# not be traced by PyInstaller, which is why the frozen build failed with
# "ModuleNotFoundError: No module named 'winnow_engine'".
from winnow_engine.app import create_app


def _configure_logging() -> None:
    # Silence harmless Windows ProactorEventLoop ConnectionResetError
    # tracebacks logged whenever the frontend WebSocket client disconnects.
    # Setting the parent logger silences asyncio.base_events / asyncio.events too.
    logging.getLogger("asyncio").setLevel(logging.CRITICAL)

    # Optional: quiet the chatty per-request INFO logs from the Gemini SDK.
    # Re-enable these if you're debugging Gemini calls.
    logging.getLogger("google_genai").setLevel(logging.WARNING)
    logging.getLogger("httpx2").setLevel(logging.WARNING)


def main() -> None:
    _configure_logging()
    host = os.environ.get("WINNOW_ENGINE_HOST", "127.0.0.1")
    port = int(os.environ.get("WINNOW_ENGINE_PORT", "8756"))
    level = os.environ.get("WINNOW_ENGINE_LOG_LEVEL", "info")
    print(f"[winnow-engine] binding to http://{host}:{port}", file=sys.stderr)
    app = create_app()
    uvicorn.run(
        app,
        host=host,
        port=port,
        log_level=level,
        access_log=False,
    )


if __name__ == "__main__":
    main()