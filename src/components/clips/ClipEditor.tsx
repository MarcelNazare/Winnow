import { useEffect, useState } from "react";
import { Button } from "@/components/ui/Button";
import { clipDownloadUrl } from "@/lib/api";
import { formatTime, scoreBadgeColor } from "@/lib/format";
import type { CaptionStyle, Clip, CropMode, UpdateClipRequest } from "@/types/clip";

interface ClipEditorProps {
  clip: Clip;
  jobBusy: boolean;
  onUpdate: (clipId: string, patch: UpdateClipRequest) => Promise<void>;
  onRender: (clipId: string) => void;
  onDelete: (clipId: string) => void;
  onSeekMs: (ms: number) => void;
  onNotify: (text: string) => void;
}

export function ClipEditor({
  clip,
  jobBusy,
  onUpdate,
  onRender,
  onDelete,
  onSeekMs,
  onNotify,
}: ClipEditorProps) {
  const [title, setTitle] = useState(clip.title);
  const [hook, setHook] = useState(clip.hook);
  const [cta, setCta] = useState(clip.cta);
  const [startSec, setStartSec] = useState((clip.start_ms / 1000).toFixed(1));
  const [endSec, setEndSec] = useState((clip.end_ms / 1000).toFixed(1));
  const [cropMode, setCropMode] = useState<CropMode>(clip.crop_mode);
  const [captionStyle, setCaptionStyle] = useState<CaptionStyle>(clip.caption_style);
  const [saving, setSaving] = useState(false);

  useEffect(() => {
    setTitle(clip.title);
    setHook(clip.hook);
    setCta(clip.cta);
    setStartSec((clip.start_ms / 1000).toFixed(1));
    setEndSec((clip.end_ms / 1000).toFixed(1));
    setCropMode(clip.crop_mode);
    setCaptionStyle(clip.caption_style);
  }, [clip]);

  async function handleSave() {
    const sMs = Math.max(0, Math.round(parseFloat(startSec) * 1000));
    const eMs = Math.max(sMs + 1000, Math.round(parseFloat(endSec) * 1000));
    setSaving(true);
    try {
      await onUpdate(clip.id, {
        title: title.trim() || clip.title,
        hook: hook.trim(),
        cta: cta.trim(),
        start_ms: sMs,
        end_ms: eMs,
        crop_mode: cropMode,
        caption_style: captionStyle,
      });
      onNotify("Clip updated");
    } finally {
      setSaving(false);
    }
  }

  function copyLinkedInPost() {
    const text = `${hook}\n\n${cta}`;
    navigator.clipboard.writeText(text);
    onNotify("Copied hook + LinkedIn CTA to clipboard");
  }

  return (
    <div className="flex min-h-0 flex-1 flex-col rounded-xl border border-white/5 bg-bg-surface">
      <div className="flex items-center justify-between border-b border-white/5 px-4 py-2.5">
        <div className="flex items-center gap-2">
          <span className="font-mono text-xs text-ink-faint">Rank #{clip.rank}</span>
          <span
            className={`rounded border px-1.5 py-0.5 font-mono text-[11px] font-semibold ${scoreBadgeColor(clip.score)}`}
          >
            Score {clip.score}/100
          </span>
          <span className="text-xs text-ink-muted">
            {formatTime(clip.start_ms)} – {formatTime(clip.end_ms)}
          </span>
        </div>

        <div className="flex items-center gap-2">
          <button
            onClick={() => onSeekMs(clip.start_ms)}
            className="text-xs text-accent hover:underline"
          >
            Jump to clip
          </button>
          <Button variant="ghost" onClick={() => onDelete(clip.id)} disabled={jobBusy}>
            Delete
          </Button>
        </div>
      </div>

      <div className="flex-1 space-y-3 overflow-y-auto p-4 text-xs">
        <div>
          <label className="mb-1 block text-[11px] font-medium text-ink-muted">Title</label>
          <input
            value={title}
            onChange={(e) => setTitle(e.target.value)}
            className="w-full rounded-lg border border-white/10 bg-bg px-3 py-1.5 text-xs text-ink focus:border-accent/50 focus:outline-none"
          />
        </div>

        <div className="rounded-lg border border-white/5 bg-bg p-3">
          <div className="text-[11px] font-medium text-ink-muted">Why it builds authority</div>
          <p className="mt-1 leading-relaxed text-ink">{clip.reason}</p>
        </div>

        <div>
          <div className="mb-1 flex items-center justify-between">
            <label className="text-[11px] font-medium text-ink-muted">Opening Hook</label>
            <button onClick={copyLinkedInPost} className="text-[11px] text-accent hover:underline">
              Copy Hook + CTA
            </button>
          </div>
          <input
            value={hook}
            onChange={(e) => setHook(e.target.value)}
            className="w-full rounded-lg border border-white/10 bg-bg px-3 py-1.5 text-xs text-ink focus:border-accent/50 focus:outline-none"
          />
        </div>

        <div>
          <label className="mb-1 block text-[11px] font-medium text-ink-muted">
            Suggested LinkedIn Post & CTA
          </label>
          <textarea
            rows={3}
            value={cta}
            onChange={(e) => setCta(e.target.value)}
            className="w-full rounded-lg border border-white/10 bg-bg px-3 py-1.5 text-xs text-ink focus:border-accent/50 focus:outline-none"
          />
        </div>

        <div className="grid grid-cols-2 gap-3 sm:grid-cols-4">
          <div>
            <label className="mb-1 block text-[11px] font-medium text-ink-muted">Start (sec)</label>
            <input
              type="number"
              step="0.5"
              value={startSec}
              onChange={(e) => setStartSec(e.target.value)}
              className="w-full rounded-lg border border-white/10 bg-bg px-2.5 py-1.5 font-mono text-xs text-ink focus:border-accent/50 focus:outline-none"
            />
          </div>
          <div>
            <label className="mb-1 block text-[11px] font-medium text-ink-muted">End (sec)</label>
            <input
              type="number"
              step="0.5"
              value={endSec}
              onChange={(e) => setEndSec(e.target.value)}
              className="w-full rounded-lg border border-white/10 bg-bg px-2.5 py-1.5 font-mono text-xs text-ink focus:border-accent/50 focus:outline-none"
            />
          </div>
          <div>
            <label className="mb-1 block text-[11px] font-medium text-ink-muted">9:16 Reframe</label>
            <select
              value={cropMode}
              onChange={(e) => setCropMode(e.target.value as CropMode)}
              className="w-full rounded-lg border border-white/10 bg-bg px-2.5 py-1.5 text-xs text-ink focus:border-accent/50 focus:outline-none"
            >
              <option value="auto">Auto (Face)</option>
              <option value="center">Center</option>
              <option value="left">Left</option>
              <option value="right">Right</option>
            </select>
          </div>
          <div>
            <label className="mb-1 block text-[11px] font-medium text-ink-muted">Captions</label>
            <select
              value={captionStyle}
              onChange={(e) => setCaptionStyle(e.target.value as CaptionStyle)}
              className="w-full rounded-lg border border-white/10 bg-bg px-2.5 py-1.5 text-xs text-ink focus:border-accent/50 focus:outline-none"
            >
              <option value="founder">Founder</option>
              <option value="minimal">Minimal</option>
              <option value="bold">Bold</option>
            </select>
          </div>
        </div>

        {clip.error && (
          <div className="rounded-lg border border-err/30 bg-err/10 px-3 py-2 text-xs text-err">
            {clip.error}
          </div>
        )}
      </div>

      <div className="flex items-center justify-between border-t border-white/5 px-4 py-3">
        <Button variant="secondary" onClick={handleSave} disabled={saving || jobBusy}>
          {saving ? "Saving…" : "Save Changes"}
        </Button>

        <div className="flex items-center gap-2">
          {clip.status === "rendered" && (
            <a
              href={clipDownloadUrl(clip.id)}
              download
              className="rounded-lg border border-white/10 bg-bg-raised px-3 py-2 text-xs font-medium text-ink hover:bg-white/10"
            >
              Download MP4
            </a>
          )}
          <Button onClick={() => onRender(clip.id)} disabled={jobBusy}>
            {clip.status === "rendered" ? "Re-render 9:16" : "Render 9:16 Clip"}
          </Button>
        </div>
      </div>
    </div>
  );
}
