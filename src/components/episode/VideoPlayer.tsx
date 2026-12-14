import { useEffect, useRef, useState } from "react";
import { mediaStreamUrl } from "@/lib/api";
import { formatTime } from "@/lib/format";
import type { Clip } from "@/types/clip";

interface VideoPlayerProps {
  sourcePath: string;
  activeClip: Clip | null;
  seekRequestMs: number | null;
}

export function VideoPlayer({ sourcePath, activeClip, seekRequestMs }: VideoPlayerProps) {
  const videoRef = useRef<HTMLVideoElement | null>(null);
  const [mode, setMode] = useState<"source" | "rendered">("source");

  const hasRendered = Boolean(activeClip?.status === "rendered" && activeClip?.output_path);

  useEffect(() => {
    if (!hasRendered && mode === "rendered") {
      setMode("source");
    }
  }, [hasRendered, mode]);

  useEffect(() => {
    if (seekRequestMs === null || !videoRef.current) return;
    if (mode !== "source") setMode("source");
    const v = videoRef.current;
    v.currentTime = seekRequestMs / 1000;
    v.play().catch(() => {});
  }, [seekRequestMs]);

  const videoSrc =
    mode === "rendered" && activeClip?.output_path
      ? mediaStreamUrl(activeClip.output_path)
      : mediaStreamUrl(sourcePath);

  return (
    <div className="flex flex-col rounded-xl border border-white/5 bg-bg-surface p-3">
      <div className="mb-2 flex items-center justify-between">
        <div className="flex items-center gap-1.5 rounded-lg bg-bg p-1 text-xs">
          <button
            onClick={() => setMode("source")}
            className={`rounded-md px-2.5 py-1 transition ${
              mode === "source" ? "bg-bg-raised text-ink" : "text-ink-muted hover:text-ink"
            }`}
          >
            Source Episode
          </button>
          <button
            disabled={!hasRendered}
            onClick={() => setMode("rendered")}
            className={`rounded-md px-2.5 py-1 transition disabled:opacity-40 ${
              mode === "rendered" ? "bg-accent text-bg font-medium" : "text-ink-muted hover:text-ink"
            }`}
          >
            Rendered 9:16
          </button>
        </div>

        {activeClip && mode === "source" && (
          <button
            onClick={() => {
              if (!videoRef.current) return;
              videoRef.current.currentTime = activeClip.start_ms / 1000;
              videoRef.current.play().catch(() => {});
            }}
            className="text-xs text-accent hover:underline"
          >
            Play clip range ({formatTime(activeClip.start_ms)} – {formatTime(activeClip.end_ms)})
          </button>
        )}
      </div>

      <div className="flex aspect-video items-center justify-center overflow-hidden rounded-lg bg-black">
        <video
          key={videoSrc}
          ref={videoRef}
          src={videoSrc}
          controls
          className={mode === "rendered" ? "h-full w-auto max-h-[360px]" : "h-full w-full max-h-[360px] object-contain"}
        />
      </div>
    </div>
  );
}
