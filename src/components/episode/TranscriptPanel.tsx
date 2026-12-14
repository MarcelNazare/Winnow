import { useMemo, useState } from "react";
import { formatTime } from "@/lib/format";
import type { Clip } from "@/types/clip";
import type { Transcript } from "@/types/project";

interface TranscriptPanelProps {
  transcript: Transcript | null;
  activeClip: Clip | null;
  onSeekMs: (ms: number) => void;
}

export function TranscriptPanel({ transcript, activeClip, onSeekMs }: TranscriptPanelProps) {
  const [query, setQuery] = useState("");

  const filtered = useMemo(() => {
    if (!transcript) return [];
    const q = query.trim().toLowerCase();
    if (!q) return transcript.segments;
    return transcript.segments.filter((s) => s.text.toLowerCase().includes(q));
  }, [transcript, query]);

  return (
    <div className="flex min-h-0 flex-1 flex-col rounded-xl border border-white/5 bg-bg-surface">
      <div className="flex items-center justify-between border-b border-white/5 px-3 py-2.5">
        <span className="text-xs font-semibold text-ink">Transcript</span>
        <input
          type="text"
          value={query}
          onChange={(e) => setQuery(e.target.value)}
          placeholder="Search transcript…"
          className="w-44 rounded-md border border-white/10 bg-bg px-2.5 py-1 text-xs text-ink placeholder:text-ink-faint focus:border-accent/50 focus:outline-none"
        />
      </div>

      <div className="flex-1 space-y-1.5 overflow-y-auto p-3">
        {!transcript ? (
          <p className="py-8 text-center text-xs text-ink-faint">
            Run Analysis to transcribe this episode locally with Whisper.
          </p>
        ) : filtered.length === 0 ? (
          <p className="py-8 text-center text-xs text-ink-faint">No matching segments.</p>
        ) : (
          filtered.map((seg) => {
            const inClip =
              activeClip !== null &&
              seg.end_ms >= activeClip.start_ms &&
              seg.start_ms <= activeClip.end_ms;
            return (
              <button
                key={seg.id}
                onClick={() => onSeekMs(seg.start_ms)}
                className={`flex w-full gap-2.5 rounded-lg px-2.5 py-1.5 text-left text-xs transition ${
                  inClip
                    ? "bg-accent/10 text-ink ring-1 ring-accent/30"
                    : "text-ink-muted hover:bg-white/5 hover:text-ink"
                }`}
              >
                <span className="shrink-0 font-mono text-[11px] text-ink-faint">
                  {formatTime(seg.start_ms)}
                </span>
                <span className="leading-relaxed">{seg.text}</span>
              </button>
            );
          })
        )}
      </div>
    </div>
  );
}
