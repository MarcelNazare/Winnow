import { useState } from "react";
import { Button } from "@/components/ui/Button";
import { Dialog } from "@/components/ui/Dialog";
import { exportProject } from "@/lib/api";
import { isTauriRuntime, openFolder, pickDirectory } from "@/lib/tauri";
import type { Clip } from "@/types/clip";

interface ExportDialogProps {
  open: boolean;
  onClose: () => void;
  projectId: string;
  clips: Clip[];
  defaultExportDir: string;
  onNotify: (kind: "success" | "error", text: string) => void;
}

export function ExportDialog({
  open,
  onClose,
  projectId,
  clips,
  defaultExportDir,
  onNotify,
}: ExportDialogProps) {
  const renderedClips = clips.filter((c) => c.status === "rendered");
  const [exportDir, setExportDir] = useState(defaultExportDir || "");
  const [includeTxt, setIncludeTxt] = useState(true);
  const [includeSrt, setIncludeSrt] = useState(false);
  const [busy, setBusy] = useState(false);
  const [exportedPath, setExportedPath] = useState<string | null>(null);

  async function handleBrowse() {
    const dir = await pickDirectory();
    if (dir) setExportDir(dir);
  }

  async function handleExport() {
    if (!exportDir.trim()) {
      onNotify("error", "Please enter or choose an export folder");
      return;
    }
    setBusy(true);
    try {
      const res = await exportProject(projectId, {
        export_dir: exportDir.trim(),
        include_linkedin_txt: includeTxt,
        include_srt: includeSrt,
      });
      setExportedPath(res.export_dir);
      onNotify("success", `Exported ${res.exported_files.length} file(s) to ${res.export_dir}`);
    } catch (e) {
      onNotify("error", e instanceof Error ? e.message : "Export failed");
    } finally {
      setBusy(false);
    }
  }

  return (
    <Dialog open={open} onClose={onClose} title="Export Rendered Clips">
      <div className="space-y-4 text-xs">
        <p className="text-ink-muted">
          Export {renderedClips.length} rendered 9:16 MP4 clip(s) into a clean folder ready to drag
          into LinkedIn, YouTube Shorts, or TikTok.
        </p>

        <div>
          <label className="mb-1 block text-[11px] font-medium text-ink-muted">
            Destination Folder
          </label>
          <div className="flex gap-2">
            <input
              value={exportDir}
              onChange={(e) => setExportDir(e.target.value)}
              placeholder="C:\Users\you\Videos\Winnow"
              className="flex-1 rounded-lg border border-white/10 bg-bg px-3 py-2 text-xs text-ink focus:border-accent/50 focus:outline-none"
            />
            {isTauriRuntime() && (
              <Button variant="secondary" onClick={handleBrowse}>
                Browse
              </Button>
            )}
          </div>
        </div>

        <label className="flex items-center gap-2 text-ink">
          <input
            type="checkbox"
            checked={includeTxt}
            onChange={(e) => setIncludeTxt(e.target.checked)}
          />
          <span>Include LinkedIn Hook + CTA text file for each clip</span>
        </label>

        <label className="flex items-center gap-2 text-ink">
          <input
            type="checkbox"
            checked={includeSrt}
            onChange={(e) => setIncludeSrt(e.target.checked)}
          />
          <span>Include .srt subtitle sidecar files</span>
        </label>

        {exportedPath && (
          <div className="flex items-center justify-between rounded-lg border border-ok/30 bg-ok/10 px-3 py-2 text-ok">
            <span className="truncate">Exported to {exportedPath}</span>
            {isTauriRuntime() && (
              <button
                onClick={() => openFolder(exportedPath)}
                className="ml-2 shrink-0 underline"
              >
                Open Folder
              </button>
            )}
          </div>
        )}

        <div className="flex justify-end gap-2 pt-2">
          <Button variant="ghost" onClick={onClose}>
            Close
          </Button>
          <Button onClick={handleExport} disabled={busy || renderedClips.length === 0}>
            {busy ? "Exporting…" : `Export ${renderedClips.length} Clip(s)`}
          </Button>
        </div>
      </div>
    </Dialog>
  );
}
