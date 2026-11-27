import { useEffect, useState } from "react";
import { health } from "@/lib/api";
import type { HealthResponse } from "@/types/api";

export type SidecarPhase = "connecting" | "ready" | "offline";

export interface SidecarState {
  phase: SidecarPhase;
  info: HealthResponse | null;
  error: string | null;
}

const POLL_MS = 1500;

export function useSidecar(): SidecarState {
  const [state, setState] = useState<SidecarState>({ phase: "connecting", info: null, error: null });

  useEffect(() => {
    let cancelled = false;
    async function tick() {
      try {
        const info = await health();
        if (!cancelled) setState({ phase: "ready", info, error: null });
      } catch (e) {
        if (!cancelled) setState({
          phase: "offline", info: null,
          error: e instanceof Error ? e.message : String(e),
        });
      }
    }
    tick();
    const id = setInterval(tick, POLL_MS);
    return () => { cancelled = true; clearInterval(id); };
  }, []);

  return state;
}