import { formatTime } from "@/lib/format";
import type { Project } from "@/types/project";

interface SidebarProps {
  projects: Project[];
  activeProjectId: string | null;
  onSelectProject: (id: string) => void;
  onNewEpisode: () => void;
  onOpenSettings: () => void;
  geminiConfigured: boolean;
}

export function Sidebar({
  projects,
  activeProjectId,
  onSelectProject,
  onNewEpisode,
  onOpenSettings,
  geminiConfigured,
}: SidebarProps) {
  return (
    <aside className="flex w-64 shrink-0 flex-col border-r border-white/5 bg-bg-surface">
      <div className="p-3">
        <button
          onClick={onNewEpisode}
          className="flex w-full items-center justify-center gap-2 rounded-lg bg-accent px-3 py-2 text-xs font-semibold text-bg transition hover:bg-accent-hover"
        >
          <span>+</span>
          <span>New Episode</span>
        </button>
      </div>

      <div className="px-3 pb-1.5 text-[11px] font-medium uppercase tracking-wider text-ink-faint">
        Episodes ({projects.length})
      </div>

      <div className="flex-1 space-y-1 overflow-y-auto px-2 pb-3">
        {projects.length === 0 ? (
          <div className="px-2 py-6 text-center text-xs text-ink-faint">
            No episodes yet. Drop a video to get started.
          </div>
        ) : (
          projects.map((p) => {
            const active = p.id === activeProjectId;
            return (
              <button
                key={p.id}
                onClick={() => onSelectProject(p.id)}
                className={`w-full rounded-lg px-2.5 py-2 text-left transition ${
                  active
                    ? "bg-white/10 text-ink"
                    : "text-ink-muted hover:bg-white/5 hover:text-ink"
                }`}
              >
                <div className="truncate text-xs font-medium">{p.name}</div>
                <div className="mt-1 flex items-center justify-between text-[11px] text-ink-faint">
                  <span>{p.media ? formatTime(p.media.duration_ms) : "—"}</span>
                  <span>
                    {p.clip_count > 0
                      ? `${p.rendered_count}/${p.clip_count} rendered`
                      : p.status}
                  </span>
                </div>
              </button>
            );
          })
        )}
      </div>

      <div className="border-t border-white/5 p-3">
        <button
          onClick={onOpenSettings}
          className="flex w-full items-center justify-between rounded-lg border border-white/5 bg-bg-raised px-3 py-2 text-xs text-ink-muted hover:text-ink"
        >
          <span>Settings & Brand Kit</span>
          <span
            className={`h-2 w-2 rounded-full ${geminiConfigured ? "bg-ok" : "bg-warn"}`}
            title={geminiConfigured ? "Gemini API key configured" : "Add Gemini API key"}
          />
        </button>
      </div>
    </aside>
  );
}
