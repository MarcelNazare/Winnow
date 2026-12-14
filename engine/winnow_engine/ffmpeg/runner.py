from __future__ import annotations

import os
import subprocess
import threading
from collections.abc import Callable
from typing import Sequence


class FFmpegError(RuntimeError):
    pass


def run_ffmpeg(
    cmd: Sequence[str],
    *,
    duration_ms: int = 0,
    on_progress: Callable[[float], None] | None = None,
) -> None:
    """Run an FFmpeg command, streaming -progress pipe:1 updates when duration_ms > 0."""
    creationflags = 0x08000000 if os.name == "nt" else 0  # CREATE_NO_WINDOW on Windows
    proc = subprocess.Popen(
        list(cmd),
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        text=True,
        encoding="utf-8",
        errors="replace",
        creationflags=creationflags,
    )
    assert proc.stdout is not None
    assert proc.stderr is not None

    stderr_chunks: list[str] = []

    def _drain_stderr() -> None:
        assert proc.stderr is not None
        stderr_chunks.append(proc.stderr.read())

    t = threading.Thread(target=_drain_stderr, daemon=True)
    t.start()

    last_pct = -1.0
    for line in proc.stdout:
        line = line.strip()
        if line.startswith("out_time_us=") and duration_ms > 0 and on_progress is not None:
            val = line.split("=", 1)[1]
            if val.isdigit():
                out_ms = int(val) / 1000.0
                pct = min(1.0, max(0.0, out_ms / float(duration_ms)))
                if pct - last_pct >= 0.02 or pct >= 0.99:
                    last_pct = pct
                    on_progress(pct)

    t.join(timeout=5.0)
    ret = proc.wait()
    if ret != 0:
        stderr_text = "".join(stderr_chunks)
        tail = "\n".join(stderr_text.strip().splitlines()[-12:])
        raise FFmpegError(f"FFmpeg exited with code {ret}: {tail}")
    if on_progress is not None:
        on_progress(1.0)
