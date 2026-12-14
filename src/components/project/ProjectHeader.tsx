import { Button } from "@/components/ui/Button";
import { formatBytes, formatTime } from "@/lib/format";
import type { ProjectDetail } from "@/types/project";

interface ProjectHeaderProps {
  project: ProjectDetail;
  jobBusy: boolean;
  onProcess: () => void;
  onReselect: () => void;
  onRenderAll: () => void;
  onOpenExport: () => void;
  onDeleteProject: () => void;
}

export function ProjectHeader({
  project,
  jobBusy,
  onProcess,
  onReselect,
  onRenderAll,
  onOpenExport,
  onDeleteProject,
}: ProjectHeaderProps) {
  const pendingCount = project.clips.filter((c) => c.status !== "rendered").length;
  const renderedCount = project.clips.filter((c) => c.status === "rendered").length;

  return (
    <div className="flex flex-wrap items-center justify-between gap-3 border-b border-white/5 bg-bg-surface px-5 py-3">
      <div className="min-w-0">
        <h1 className="truncate text-base font-semibold text-ink">{project.name}</h1>
        <div className="mt-0.5 flex flex-wrap items-center gap-2 text-xs text-ink-faint">
          {project.media && (
            <>
              <span>{formatTime(project.media.duration_ms)}</span>
              <span>·</span>
              <span>
                {project.media.width}×{project.media.height}
              </span>
              <span>·</span>
              <span>{formatBytes(project.media.file_size_bytes)}</span>
            </>
          )}
          {project.error && (
            <span className="text-err">· {project.error}</span>
          )}
        </div>
      </div>

      <div className="flex flex-wrap items-center gap-2">
        {!project.transcript || project.clips.length === 0 ? (
          <Button onClick={onProcess} disabled={jobBusy}>
            {project.transcript ? "Select Authority Moments" : "Transcribe & Find Moments"}
          </Button>
        ) : (
          <>
            <Button variant="secondary" onClick={onReselect} disabled={jobBusy}>
              Re-pick Moments
            </Button>
            {pendingCount > 0 && (
              <Button onClick={onRenderAll} disabled={jobBusy}>
                Render All ({pendingCount})
              </Button>
            )}
            {renderedCount > 0 && (
              <Button variant="secondary" onClick={onOpenExport} disabled={jobBusy}>
                Export Folder ({renderedCount})
              </Button>
            )}
          </>
        )}
        <Button variant="ghost" onClick={onDeleteProject} disabled={jobBusy}>
          Delete
        </Button>
      </div>
    </div>
  );
}
