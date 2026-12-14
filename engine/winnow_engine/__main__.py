from __future__ import annotations

import logging
import os
import sys

import uvicorn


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
    uvicorn.run(
        "winnow_engine.app:app",
        host=host,
        port=port,
        log_level=level,
        access_log=False,
    )


if __name__ == "__main__":
    main()