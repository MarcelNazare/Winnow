import { StatusBar } from "./components/layout/StatusBar";
import { TitleBar } from "./components/layout/TitleBar";
import { useSidecar } from "./hooks/useSidecar";

export default function App() {
  const sidecar = useSidecar();
  const ready = sidecar.phase === "ready";

  return (
    <div className="flex h-screen flex-col bg-bg text-ink">
      <TitleBar />
      <main className="flex flex-1 items-center justify-center p-8">
        <div className="max-w-xl text-center">
          <h1 className="text-4xl font-semibold tracking-tight">
            One episode in.<br /><span className="text-accent">A month of authority out.</span>
          </h1>
          <p className="mt-4 text-sm text-ink-muted">
            Winnow finds the ten moments that make you sound like the expert â€” and
            turns them into branded short videos. On your laptop. Uploaded nowhere.
          </p>
          <div className="mt-8 inline-flex items-center gap-3 rounded-lg border border-white/5 bg-bg-surface px-4 py-3 text-xs text-ink-muted">
            <span className={`h-2 w-2 rounded-full ${ready ? "bg-ok" : sidecar.phase === "connecting" ? "bg-warn" : "bg-err"}`} />
            {ready ? (
              <span>
                Engine online Â· {sidecar.info?.platform} Â· ffmpeg:{" "}
                <span className="font-mono text-ink-faint">{sidecar.info?.ffmpeg}</span>
              </span>
            ) : sidecar.phase === "connecting" ? (
              <span>Connecting to engineâ€¦</span>
            ) : (
              <span>
                Engine offline â€” start it with{" "}
                <code className="rounded bg-bg-raised px-1.5 py-0.5 font-mono text-ink">python -m winnow_engine</code>
              </span>
            )}
          </div>
          <p className="mt-6 text-xs text-ink-faint">
            Drop an episode here in Phase 2 â†’ transcription, clip selection, render.
          </p>
        </div>
      </main>
      <StatusBar />
    </div>
  );
}