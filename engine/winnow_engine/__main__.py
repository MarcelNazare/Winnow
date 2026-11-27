from __future__ import annotations
import os, sys
import uvicorn

def main() -> None:
    host = os.environ.get("WINNOW_ENGINE_HOST", "127.0.0.1")
    port = int(os.environ.get("WINNOW_ENGINE_PORT", "8756"))
    level = os.environ.get("WINNOW_ENGINE_LOG_LEVEL", "info")
    print(f"[winnow-engine] binding to http://{host}:{port}", file=sys.stderr)
    uvicorn.run("winnow_engine.app:app", host=host, port=port, log_level=level, access_log=False)

if __name__ == "__main__":
    main()