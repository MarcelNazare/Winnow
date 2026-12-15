import { useCallback, useEffect, useMemo, useRef, useState } from "react";
import { ClipEditor } from "./components/clips/ClipEditor";
import { ClipList } from "./components/clips/ClipList";
import { ExportDialog } from "./components/clips/ExportDialog";
import { EpisodeDropzone } from "./components/episode/EpisodeDropzone";
import { PipelineStatus } from "./components/episode/PipelineStatus";
import { TranscriptPanel } from "./components/episode/TranscriptPanel";
import { VideoPlayer } from "./components/episode/VideoPlayer";
import { Sidebar } from "./components/layout/Sidebar";
import { StatusBar } from "./components/layout/StatusBar";
import { TitleBar } from "./components/layout/TitleBar";
import { ProjectHeader } from "./components/project/ProjectHeader";
import { SettingsDialog } from "./components/settings/Settings";
import { ToastList, type ToastMessage } from "./components/ui/Toast";
import { useSidecar } from "./hooks/useSidecar";
import {
  createProject,
  deleteClip,
  deleteProject,
  getProject,
  getSettings,
  listProjects,
  processProject,
  renderAllClips,
  renderClip,
  reselectClips,
  updateClip,
  uploadProject,
} from "./lib/api";
import { connectJobsWebSocket } from "./lib/ws";
import type { JobEvent, UserSettings } from "./types/api";
import type { UpdateClipRequest } from "./types/clip";
import type { Project, ProjectDetail } from "./types/project";

const IS_DEV = import.meta.env.DEV;
const TOAST_TTL_MS = 5000;

export default function App() {
  const sidecar = useSidecar();
  const ready = sidecar.phase === "ready";

  const [projects, setProjects] = useState<Project[]>([]);
  const [activeProjectId, setActiveProjectId] = useState<string | null>(null);
  const [activeDetail, setActiveDetail] = useState<ProjectDetail | null>(null);
  const [activeClipId, setActiveClipId] = useState<string | null>(null);
  const [seekRequestMs, setSeekRequestMs] = useState<number | null>(null);
  const [busyCreate, setBusyCreate] = useState(false);

  const [activeJob, setActiveJob] = useState<JobEvent | null>(null);
  const [settingsOpen, setSettingsOpen] = useState(false);
  const [exportOpen, setExportOpen] = useState(false);
  const [userSettings, setUserSettings] = useState<UserSettings | null>(null);
  const [geminiConfigured, setGeminiConfigured] = useState(false);
  const [toasts, setToasts] = useState<ToastMessage[]>([]);

  const toastTimersRef = useRef>(new Map());
  const activeProjectIdRef = useRef<string | null>(null);
  activeProjectIdRef.current = activeProjectId;

  const dismissToast = useCallback((id: string) => {
    const timer = toastTimersRef.current.get(id);
    if (timer !== undefined) {
      window.clearTimeout(timer);
      toastTimersRef.current.delete(id);
    }
    setToasts((prev) => prev.filter((t) => t.id !== id));
  }, []);

  const notify = useCallback(
    (kind: ToastMessage["kind"], text: string) => {
      const id =
        typeof crypto !== "undefined" && "randomUUID" in crypto
          ? crypto.randomUUID()
          : `${Date.now()}-${Math.random().toString(36).slice(2, 9)}`;

      setToasts((prev) => [...prev.slice(-4), { id, kind, text }]);

      const timer = window.setTimeout(() => {
        toastTimersRef.current.delete(id);
        setToasts((prev) => prev.filter((t) => t.id !== id));
      }, TOAST_TTL_MS);

      toastTimersRef.current.set(id, timer);
    },
    [],
  );

  // Clean up any pending toast timers on unmount
  useEffect(() => {
    const timers = toastTimersRef.current;
    return () => {
      timers.forEach((timer) => window.clearTimeout(timer));
      timers.clear();
    };
  }, []);

  const refreshProjects = useCallback(async () => {
    try {
      const list = await listProjects();
      setProjects(list);
    } catch {
      // Engine may still be warming up or reconnecting
    }
  }, []);

  const refreshActiveDetail = useCallback(async (projectId: string) => {
    try {
      const detail = await getProject(projectId);
      // Guard against stale responses if user switched episodes mid-request
      if (activeProjectIdRef.current !== projectId) return;
      setActiveDetail(detail);
      setActiveClipId((prev) => {
        if (prev && detail.clips.some((c) => c.id === prev)) return prev;
        return detail.clips[0]?.id ?? null;
      });
    } catch {
      // Handled by connection / retry state
    }
  }, []);

  // Initial load once engine comes online
  useEffect(() => {
    if (!ready) return;
    let cancelled = false;

    refreshProjects();
    getSettings()
      .then((res) => {
        if (cancelled) return;
        setUserSettings(res.settings);
        setGeminiConfigured(
          res.gemini_key_configured || res.settings.llm_provider === "openai_compatible",
        );
      })
      .catch(() => {
        if (!cancelled) {
          notify("error", "Could not load engine settings");
        }
      });

    return () => {
      cancelled = true;
    };
  }, [ready, refreshProjects, notify]);

  // Load project detail when selected
  useEffect(() => {
    if (!ready || !activeProjectId) {
      setActiveDetail(null);
      setActiveClipId(null);
      return;
    }
    refreshActiveDetail(activeProjectId);
  }, [ready, activeProjectId, refreshActiveDetail]);

  // WebSocket live job updates (uses ref for activeProjectId to avoid reconnecting on episode switch)
  useEffect(() => {
    if (!ready) return;
    return connectJobsWebSocket((ev) => {
      setActiveJob(ev);
      if (ev.type === "job_completed" || ev.type === "job_failed") {
        refreshProjects();
        if (ev.project_id === activeProjectIdRef.current) {
          refreshActiveDetail(ev.project_id);
        }
        if (ev.type === "job_completed") {
          notify("success", ev.message || "Job completed");
        } else {
          notify("error", ev.error || ev.message || "Processing job failed");
        }
      }
    });
  }, [ready, refreshProjects, refreshActiveDetail, notify]);

  const jobBusy =
    activeJob !== null &&
    (activeJob.status === "queued" || activeJob.status === "running") &&
    activeJob.project_id === activeProjectId;

  const activeClip = useMemo(() => {
    if (!activeDetail || !activeClipId) return null;
    return activeDetail.clips.find((c) => c.id === activeClipId) ?? null;
  }, [activeDetail, activeClipId]);

  const sidecarError =
    "error" in sidecar && typeof sidecar.error === "string" ? sidecar.error : null;

  const handleRetryConnection = useCallback(() => {
    if ("retry" in sidecar && typeof sidecar.retry === "function") {
      sidecar.retry();
      return;
    }
    if ("reconnect" in sidecar && typeof sidecar.reconnect === "function") {
      sidecar.reconnect();
      return;
    }
    window.location.reload();
  }, [sidecar]);

  async function handleCreateFromPath(path: string) {
    setBusyCreate(true);
    try {
      const proj = await createProject(path);
      await refreshProjects();
      setActiveProjectId(proj.id);
      notify("success", `Loaded "${proj.name}"`);
    } catch (e) {
      notify("error", e instanceof Error ? e.message : "Failed to load video");
    } finally {
      setBusyCreate(false);
    }
  }

  async function handleUploadFile(file: File) {
    setBusyCreate(true);
    try {
      const proj = await uploadProject(file);
      await refreshProjects();
      setActiveProjectId(proj.id);
      notify("success", `Loaded "${proj.name}"`);
    } catch (e) {
      notify("error", e instanceof Error ? e.message : "Failed to upload video");
    } finally {
      setBusyCreate(false);
    }
  }

  async function handleProcess() {
    if (!activeProjectId) return;
    try {
      await processProject(activeProjectId);
    } catch (e) {
      notify("error", e instanceof Error ? e.message : "Failed to start processing");
    }
  }

  async function handleReselect() {
    if (!activeProjectId) return;
    try {
      await reselectClips(activeProjectId);
    } catch (e) {
      notify("error", e instanceof Error ? e.message : "Failed to re-select clips");
    }
  }

  async function handleRenderAll() {
    if (!activeProjectId) return;
    try {
      await renderAllClips(activeProjectId);
    } catch (e) {
      notify("error", e instanceof Error ? e.message : "Failed to start batch render");
    }
  }

  async function handleRenderClip(clipId: string) {
    try {
      await renderClip(clipId);
    } catch (e) {
      notify("error", e instanceof Error ? e.message : "Failed to start render");
    }
  }

  async function handleUpdateClip(clipId: string, patch: UpdateClipRequest) {
    try {
      await updateClip(clipId, patch);
      if (activeProjectId) await refreshActiveDetail(activeProjectId);
    } catch (e) {
      notify("error", e instanceof Error ? e.message : "Failed to update clip");
    }
  }

  async function handleDeleteClip(clipId: string) {
    try {
      await deleteClip(clipId);
      if (activeProjectId) await refreshActiveDetail(activeProjectId);
      await refreshProjects();
      notify("info", "Clip deleted");
    } catch (e) {
      notify("error", e instanceof Error ? e.message : "Failed to delete clip");
    }
  }

  async function handleDeleteProject() {
    if (!activeProjectId) return;
    try {
      await deleteProject(activeProjectId);
      setActiveProjectId(null);
      setActiveDetail(null);
      await refreshProjects();
      notify("info", "Episode deleted");
    } catch (e) {
      notify("error", e instanceof Error ? e.message : "Failed to delete episode");
    }
  }

  return (
    <div className="flex h-screen flex-col bg-bg text-ink">
      <TitleBar />

      <div className="flex min-h-0 flex-1">
        <Sidebar
          projects={projects}
          activeProjectId={activeProjectId}
          onSelectProject={(id) => setActiveProjectId(id)}
          onNewEpisode={() => setActiveProjectId(null)}
          onOpenSettings={() => setSettingsOpen(true)}
          geminiConfigured={geminiConfigured}
        />

        <main className="flex min-w-0 flex-1 flex-col overflow-hidden">
          {!ready ? (
            <div className="flex flex-1 items-center justify-center p-8 text-center">
              <div className="max-w-md rounded-xl border border-white/5 bg-bg-surface p-6 shadow-lg">
                <div
                  className={`mx-auto mb-3 h-2.5 w-2.5 rounded-full ${
                    sidecar.phase === "connecting" ? "animate-pulse bg-warn" : "bg-red-400"
                  }`}
                />
                <p className="text-sm font-medium text-ink">
                  {sidecar.phase === "connecting"
                    ? "Starting Winnow AI Engine…"
                    : "Winnow Engine is unavailable"}
                </p>

                {sidecar.phase === "connecting" ? (
                  <p className="mt-2 text-xs text-ink-muted">
                    Initializing the local transcription and video processing service. This may take
                    a few seconds on first launch.
                  </p>
                ) : IS_DEV ? (
                  <p className="mt-2 text-xs text-ink-muted">
                    In dev mode, start the sidecar with{" "}
                    <code className="rounded bg-bg-raised px-1.5 py-0.5 font-mono text-ink">
                      cd engine && uv run python -m winnow_engine
                    </code>
                  </p>
                ) : (
                  <div className="mt-2 space-y-3">
                    <p className="text-xs text-ink-muted">
                      The local processing service could not be reached. Another instance may still
                      be shutting down or blocked by local security software.
                    </p>
                    {sidecarError && (
                      <p className="rounded bg-bg-raised px-2.5 py-1.5 font-mono text-[11px] text-ink-faint">
                        {sidecarError}
                      </p>
                    )}
                    <button
                      type="button"
                      onClick={handleRetryConnection}
                      className="inline-flex items-center justify-center rounded-lg bg-white/10 px-3.5 py-1.5 text-xs font-medium text-ink transition hover:bg-white/15"
                    >
                      Retry Connection
                    </button>
                  </div>
                )}
              </div>
            </div>
          ) : !activeDetail ? (
            <EpisodeDropzone
              ready={ready}
              busy={busyCreate}
              onCreateFromPath={handleCreateFromPath}
              onUploadFile={handleUploadFile}
              onOpenSettings={() => setSettingsOpen(true)}
              geminiConfigured={geminiConfigured}
            />
          ) : (
            <div className="flex min-h-0 flex-1 flex-col">
              <ProjectHeader
                project={activeDetail}
                jobBusy={jobBusy}
                onProcess={handleProcess}
                onReselect={handleReselect}
                onRenderAll={handleRenderAll}
                onOpenExport={() => setExportOpen(true)}
                onDeleteProject={handleDeleteProject}
              />

              <PipelineStatus job={activeJob?.project_id === activeDetail.id ? activeJob : null} />

              <div className="grid min-h-0 flex-1 grid-cols-1 gap-4 overflow-hidden p-4 lg:grid-cols-12">
                <div className="flex min-h-0 flex-col gap-4 lg:col-span-5">
                  <VideoPlayer
                    sourcePath={activeDetail.source_path}
                    activeClip={activeClip}
                    seekRequestMs={seekRequestMs}
                  />
                  <TranscriptPanel
                    transcript={activeDetail.transcript}
                    activeClip={activeClip}
                    onSeekMs={(ms) => setSeekRequestMs(ms)}
                  />
                </div>

                <div className="flex min-h-0 flex-col gap-4 lg:col-span-7">
                  <ClipList
                    clips={activeDetail.clips}
                    activeClipId={activeClipId}
                    onSelectClip={(id) => setActiveClipId(id)}
                  />

                  {activeClip ? (
                    <ClipEditor
                      clip={activeClip}
                      jobBusy={jobBusy}
                      onUpdate={handleUpdateClip}
                      onRender={handleRenderClip}
                      onDelete={handleDeleteClip}
                      onSeekMs={(ms) => setSeekRequestMs(ms)}
                      onNotify={(text) => notify("success", text)}
                    />
                  ) : (
                    <div className="flex flex-1 items-center justify-center rounded-xl border border-white/5 bg-bg-surface p-6 text-center text-xs text-ink-faint">
                      {activeDetail.clips.length === 0
                        ? 'Click "Transcribe & Find Moments" above to extract the 10 strongest authority clips.'
                        : "Select a clip above to review its hook, LinkedIn CTA, framing, and render options."}
                    </div>
                  )}
                </div>
              </div>
            </div>
          )}
        </main>
      </div>

      <StatusBar />

      <SettingsDialog
        open={settingsOpen}
        onClose={() => setSettingsOpen(false)}
        initialSettings={userSettings}
        onSaved={(s, ok) => {
          setUserSettings(s);
          setGeminiConfigured(ok || s.llm_provider === "openai_compatible");
        }}
        onNotify={notify}
      />

      {activeDetail && (
        <ExportDialog
          open={exportOpen}
          onClose={() => setExportOpen(false)}
          projectId={activeDetail.id}
          clips={activeDetail.clips}
          defaultExportDir={userSettings?.default_export_dir ?? ""}
          onNotify={notify}
        />
      )}

      <ToastList toasts={toasts} onDismiss={dismissToast} />
    </div>
  );
}
