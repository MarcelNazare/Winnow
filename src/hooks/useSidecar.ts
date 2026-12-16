import { useEffect, useRef, useState } from "react";
import { health } from "@/lib/api";
import type { HealthResponse } from "@/types/api";

export type SidecarPhase = "connecting" | "ready" | "offline";

export interface SidecarState {
  phase: SidecarPhase;
  info: HealthResponse | null;
  error: string | null;
}

const POLL_MS = 1500;

/**
 * How long to show "connecting" before showing "offline" after startup.
 *
 * The engine (bundled via PyInstaller) takes ~1s to bind its port. The
 * first health poll fires immediately on mount — well before the port
 * is listening — and would otherwise flip the phase straight to
 * "offline". This grace period lets the UI display a "Starting…"
 * state during normal boot.
 *
 * Only applies during initial startup. If the engine was previously
 * ready and then becomes unreachable, we transition to "offline"
 * immediately — that's a real disconnect, not a boot delay.
 */
const STARTUP_GRACE_MS = 5_000;

export function useSidecar(): SidecarState {
  const [state, setState] = useState<SidecarState>({
    phase: "connecting",
    info: null,
    error: null,
  });

  // Timestamp of first mount — used to measure the grace period
  const startedAtRef = useRef(Date.now());
  // Set to true the first time we successfully reach the engine.
  // After that, "offline" wins immediately on any failure.
  const everReadyRef = useRef(false);

  useEffect(() => {
    let cancelled = false;

    async function tick() {
      try {
        const info = await health();
        if (cancelled) return;
        everReadyRef.current = true;
        setState({ phase: "ready", info, error: null });
      } catch (e) {
        if (cancelled) return;
        const elapsed = Date.now() - startedAtRef.current;
        const wasReady = everReadyRef.current;
        const stillStarting = !wasReady && elapsed < STARTUP_GRACE_MS;
        setState({
          phase: stillStarting ? "connecting" : "offline",
          info: null,
          error: e instanceof Error ? e.message : String(e),
        });
      }
    }

    tick();
    const id = setInterval(tick, POLL_MS);
    return () => {
      cancelled = true;
      clearInterval(id);
    };
  }, []);

  return state;
}