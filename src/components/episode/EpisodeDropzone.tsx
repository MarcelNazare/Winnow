import { useRef, useState, type DragEvent } from "react";
import { Button } from "@/components/ui/Button";
import { isTauriRuntime, pickVideoFile } from "@/lib/tauri";

interface EpisodeDropzoneProps {
  ready: boolean;
  busy: boolean;
  onCreateFromPath: (path: string) => void;
  onUploadFile: (file: File) => void;
  onOpenSettings: () => void;
  geminiConfigured: boolean;
}

export function EpisodeDropzone({
  ready,
  busy,
  onCreateFromPath,
  onUploadFile,
  onOpenSettings,
  geminiConfigured,
}: EpisodeDropzoneProps) {
  const [dragging, setDragging] = useState(false);
  const [manualPath, setManualPath] = useState("");
  const fileInputRef = useRef<HTMLInputElement | null>(null);

  async function handleBrowse() {
    if (isTauriRuntime()) {
      const path = await pickVideoFile();
      if (path) onCreateFromPath(path);
    } else {
      fileInputRef.current?.click();
    }
  }

  function handleDrop(e: DragEvent<HTMLDivElement>) {
    e.preventDefault();
    setDragging(false);
    const file = e.dataTransfer.files?.[0];
    if (file) {
      onUploadFile(file);
    }
  }

  return (
    <div className="flex flex-1 items-center justify-center p-8">
      <div className="w-full max-w-2xl">
        <div className="text-center">
          <h1 className="text-3xl font-semibold tracking-tight">
            One episode in. <span className="text-accent">A month of authority out.</span>
          </h1>
          <p className="mt-2 text-sm text-ink-muted">
            Drop a long-form B2B podcast or interview. Winnow transcribes locally, finds the 10
            strongest authority moments, reframes to 9:16, and burns branded captions.
          </p>
        </div>

        {!geminiConfigured && (
          <div className="mt-5 flex items-center justify-between rounded-lg border border-warn/30 bg-warn/10 px-4 py-2.5 text-xs text-warn">
            <span>Add your free Gemini API key to enable AI authority-moment selection.</span>
            <button
              onClick={onOpenSettings}
              className="rounded bg-warn px-2.5 py-1 font-semibold text-bg hover:opacity-90"
            >
              Configure Key
            </button>
          </div>
        )}

        <div
          onDragOver={(e) => {
            e.preventDefault();
            setDragging(true);
          }}
          onDragLeave={() => setDragging(false)}
          onDrop={handleDrop}
          className={`mt-6 flex flex-col items-center justify-center rounded-2xl border-2 border-dashed p-10 text-center transition ${
            dragging
              ? "border-accent bg-accent/5"
              : "border-white/10 bg-bg-surface hover:border-white/20"
          }`}
        >
          <div className="rounded-full bg-bg-raised px-3 py-1 text-[11px] font-medium text-accent">
            100% Local · Never Uploaded
          </div>
          <p className="mt-4 text-sm font-medium text-ink">
            {busy ? "Loading episode…" : "Drag & drop your episode video here"}
          </p>
          <p className="mt-1 text-xs text-ink-faint">MP4, MOV, MKV, WebM, or audio files</p>

          <div className="mt-5 flex items-center gap-3">
            <Button onClick={handleBrowse} disabled={!ready || busy}>
              {isTauriRuntime() ? "Choose Video File" : "Browse Video File"}
            </Button>
          </div>

          <input
            ref={fileInputRef}
            type="file"
            accept="video/*,audio/*"
            className="hidden"
            onChange={(e) => {
              const f = e.target.files?.[0];
              if (f) onUploadFile(f);
            }}
          />
        </div>

        <form
          onSubmit={(e) => {
            e.preventDefault();
            if (manualPath.trim()) onCreateFromPath(manualPath.trim());
          }}
          className="mt-4 flex gap-2"
        >
          <input
            type="text"
            value={manualPath}
            onChange={(e) => setManualPath(e.target.value)}
            placeholder="Or paste local file path (e.g. C:\Podcasts\episode-42.mp4)"
            className="flex-1 rounded-lg border border-white/10 bg-bg-surface px-3 py-2 text-xs text-ink placeholder:text-ink-faint focus:border-accent/50 focus:outline-none"
          />
          <Button type="submit" variant="secondary" disabled={!ready || busy || !manualPath.trim()}>
            Load Path
          </Button>
        </form>
      </div>
    </div>
  );
}
