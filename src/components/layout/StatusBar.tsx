import { useSidecar } from "@/hooks/useSidecar";

const phaseLabel: Record<string, string> = {
  connecting: "Connecting to engineâ€¦",
  ready: "Engine ready",
  offline: "Engine offline",
};

const phaseColor: Record<string, string> = {
  connecting: "bg-warn",
  ready: "bg-ok",
  offline: "bg-err",
};

export function StatusBar() {
  const s = useSidecar();
  return (
    <div className="flex h-8 items-center justify-between border-t border-white/5 bg-bg-surface px-4 text-xs text-ink-muted">
      <div className="flex items-center gap-2">
        <span className={`h-2 w-2 rounded-full ${phaseColor[s.phase]}`} />
        <span>{phaseLabel[s.phase]}</span>
        {s.info && <span className="text-ink-faint">Â· v{s.info.version} Â· py{s.info.python}</span>}
      </div>
      {s.phase === "offline" && s.error && <span className="text-err">{s.error}</span>}
    </div>
  );
}