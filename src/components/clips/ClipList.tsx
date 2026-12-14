import { formatTime, scoreBadgeColor } from "@/lib/format";
import type { Clip } from "@/types/clip";

interface ClipListProps {
  clips: Clip[];
  activeClipId: string | null;
  onSelectClip: (id: string) => void;
}

const statusDot: Record<string, string> = {
  pending: "bg-ink-faint",
  rendering: "bg-warn animate-pulse",
  rendered: "bg-ok",
  failed: "bg-err",
};

export function ClipList({ clips, activeClipId, onSelectClip }: ClipListProps) {
  return (
    <div className="flex flex-col rounded-xl border border-white/5 bg-bg-surface">
      <div className="flex items-center justify-between border-b border-white/5 px-3.5 py-2.5">
        <span className="text-xs font-semibold text-ink">
          Ranked Authority Moments ({clips.length})
        </span>
        <span className="text-[11px] text-ink-faint">Sorted by inbound potential</span>
      </div>

      <div className="max-h-64 space-y-1 overflow-y-auto p-2">
        {clips.length === 0 ? (
          <p className="py-6 text-center text-xs text-ink-faint">
            No clips selected yet. Run analysis to find the top moments.
          </p>
        ) : (
          clips.map((clip) => {
            const active = clip.id === activeClipId;
            return (
              <button
                key={clip.id}
                onClick={() => onSelectClip(clip.id)}
                className={`flex w-full items-center justify-between gap-3 rounded-lg px-3 py-2 text-left transition ${
                  active
                    ? "bg-white/10 ring-1 ring-accent/40"
                    : "hover:bg-white/5"
                }`}
              >
                <div className="min-w-0 flex-1">
                  <div className="flex items-center gap-2">
                    <span className="font-mono text-[11px] text-ink-faint">#{clip.rank}</span>
                    <span className={`h-1.5 w-1.5 rounded-full ${statusDot[clip.status]}`} />
                    <span className="truncate text-xs font-medium text-ink">{clip.title}</span>
                  </div>
                  <div className="mt-0.5 flex items-center gap-2 text-[11px] text-ink-faint">
                    <span className="font-mono">
                      {formatTime(clip.start_ms)} – {formatTime(clip.end_ms)}
                    </span>
                    <span>·</span>
                    <span>{Math.round((clip.end_ms - clip.start_ms) / 1000)}s</span>
                  </div>
                </div>

                <span
                  className={`shrink-0 rounded-md border px-2 py-0.5 font-mono text-[11px] font-semibold ${scoreBadgeColor(clip.score)}`}
                >
                  {clip.score}
                </span>
              </button>
            );
          })
        )}
      </div>
    </div>
  );
}
