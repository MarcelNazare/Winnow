import { Progress } from "@/components/ui/Progress";
import type { JobEvent } from "@/types/api";

interface PipelineStatusProps {
  job: JobEvent | null;
}

export function PipelineStatus({ job }: PipelineStatusProps) {
  if (!job || (job.status !== "queued" && job.status !== "running")) return null;

  return (
    <div className="border-b border-white/5 bg-bg-surface/80 px-5 py-2.5">
      <div className="flex items-center justify-between text-xs">
        <div className="flex items-center gap-2">
          <span className="h-2 w-2 animate-pulse rounded-full bg-accent" />
          <span className="font-medium text-ink">{job.message || job.stage}</span>
        </div>
        <span className="font-mono text-ink-muted">{Math.round(job.progress * 100)}%</span>
      </div>
      <Progress value={job.progress} className="mt-2" />
    </div>
  );
}
