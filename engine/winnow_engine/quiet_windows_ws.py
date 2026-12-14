"""
Silence the harmless Windows ProactorEventLoop ConnectionResetError tracebacks
that print whenever a WebSocket client (the Tauri frontend) disconnects.

The traceback comes from asyncio.proactor_events._ProactorBasePipeTransport
._call_connection_lost() calling self._sock.shutdown() on an already-dead
socket. We patch that method at import time — before any connection is made —
so the fix cannot be overridden by logging reconfiguration or a loop-level
exception handler reset.
"""
from __future__ import annotations

import sys


def install() -> None:
    if sys.platform != "win32":
        return

    from asyncio.proactor_events import _ProactorBasePipeTransport

    if getattr(_ProactorBasePipeTransport, "_winnow_patched", False):
        return

    _orig = _ProactorBasePipeTransport._call_connection_lost

    def _safe_connection_lost(self, exc):
        try:
            return _orig(self, exc)
        except (ConnectionResetError, ConnectionAbortedError):
            # Peer (Tauri frontend / browser) disconnected before we could
            # cleanly shut down. Harmless: the socket is already dead.
            return

    _ProactorBasePipeTransport._call_connection_lost = _safe_connection_lost
    _ProactorBasePipeTransport._winnow_patched = True