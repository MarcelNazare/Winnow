import type { JobEvent } from "@/types/api";

const WS_URL = "ws://127.0.0.1:8756/api/ws/jobs";

export function connectJobsWebSocket(onEvent: (event: JobEvent) => void): () => void {
  let ws: WebSocket | null = null;
  let closed = false;
  let reconnectTimer: number | null = null;

  function connect() {
    if (closed) return;
    ws = new WebSocket(WS_URL);
    ws.onmessage = (msg) => {
      try {
        const parsed = JSON.parse(String(msg.data)) as JobEvent;
        onEvent(parsed);
      } catch {
        // ignore malformed event
      }
    };
    ws.onclose = () => {
      if (!closed) {
        reconnectTimer = window.setTimeout(connect, 2000);
      }
    };
    ws.onerror = () => {
      ws?.close();
    };
  }

  connect();

  return () => {
    closed = true;
    if (reconnectTimer !== null) window.clearTimeout(reconnectTimer);
    ws?.close();
  };
}
