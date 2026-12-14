import type {
  ExportResponse,
  HealthResponse,
  JobResponse,
  SettingsResponse,
  UserSettings,
} from "@/types/api";
import type { Clip, UpdateClipRequest } from "@/types/clip";
import type { Project, ProjectDetail } from "@/types/project";

export const API_BASE = "http://127.0.0.1:8756/api";

async function request<T>(path: string, init?: RequestInit, timeoutMs = 15000): Promise<T> {
  const ctrl = new AbortController();
  const t = setTimeout(() => ctrl.abort(), timeoutMs);
  try {
    const res = await fetch(`${API_BASE}${path}`, {
      ...init,
      signal: ctrl.signal,
      headers: {
        ...(init?.body instanceof FormData ? {} : { "Content-Type": "application/json" }),
        ...(init?.headers ?? {}),
      },
    });
    if (!res.ok) {
      let detail = `HTTP ${res.status}`;
      try {
        const err = await res.json();
        if (err?.detail) detail = String(err.detail);
      } catch {
        // ignore parse failure
      }
      throw new Error(detail);
    }
    return (await res.json()) as T;
  } finally {
    clearTimeout(t);
  }
}

export function health(): Promise<HealthResponse> {
  return request<HealthResponse>("/health", undefined, 1500);
}

export function listProjects(): Promise<Project[]> {
  return request<Project[]>("/projects");
}

export function getProject(id: string): Promise<ProjectDetail> {
  return request<ProjectDetail>(`/projects/${id}`);
}

export function createProject(sourcePath: string, name?: string): Promise<Project> {
  return request<Project>("/projects", {
    method: "POST",
    body: JSON.stringify({ source_path: sourcePath, name }),
  });
}

export function uploadProject(file: File): Promise<Project> {
  const form = new FormData();
  form.append("file", file);
  return request<Project>("/projects/upload", { method: "POST", body: form }, 120000);
}

export function deleteProject(id: string): Promise<{ deleted: boolean }> {
  return request<{ deleted: boolean }>(`/projects/${id}`, { method: "DELETE" });
}

export function processProject(
  id: string,
  opts?: { force_transcribe?: boolean; force_select?: boolean; target_clips?: number },
): Promise<JobResponse> {
  return request<JobResponse>(`/projects/${id}/process`, {
    method: "POST",
    body: JSON.stringify(opts ?? {}),
  });
}

export function reselectClips(id: string): Promise<JobResponse> {
  return request<JobResponse>(`/projects/${id}/select`, { method: "POST" });
}

export function updateClip(clipId: string, patch: UpdateClipRequest): Promise<Clip> {
  return request<Clip>(`/clips/${clipId}`, {
    method: "PATCH",
    body: JSON.stringify(patch),
  });
}

export function deleteClip(clipId: string): Promise<{ deleted: boolean }> {
  return request<{ deleted: boolean }>(`/clips/${clipId}`, { method: "DELETE" });
}

export function renderClip(clipId: string): Promise<JobResponse> {
  return request<JobResponse>(`/clips/${clipId}/render`, { method: "POST" });
}

export function renderAllClips(projectId: string): Promise<JobResponse> {
  return request<JobResponse>(`/projects/${projectId}/render-all`, { method: "POST" });
}

export function exportProject(
  projectId: string,
  payload: {
    export_dir: string;
    clip_ids?: string[];
    include_linkedin_txt?: boolean;
    include_srt?: boolean;
  },
): Promise<ExportResponse> {
  return request<ExportResponse>(`/projects/${projectId}/export`, {
    method: "POST",
    body: JSON.stringify(payload),
  });
}

export function getSettings(): Promise<SettingsResponse> {
  return request<SettingsResponse>("/settings");
}

export function updateSettings(
  patch: Partial<Omit<UserSettings, "brand_kit">> & { brand_kit?: UserSettings["brand_kit"] },
): Promise<SettingsResponse> {
  return request<SettingsResponse>("/settings", {
    method: "PUT",
    body: JSON.stringify(patch),
  });
}

export function mediaStreamUrl(filePath: string): string {
  return `${API_BASE}/media/stream?path=${encodeURIComponent(filePath)}`;
}

export function clipDownloadUrl(clipId: string): string {
  return `${API_BASE}/clips/${clipId}/download`;
}
