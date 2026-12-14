import type { CaptionStyle } from "./clip";

export interface HealthResponse {
  status: string;
  version: string;
  uptime_seconds: number;
  python: string;
  platform: string;
  ffmpeg: string;
  data_dir: string;
}

export interface SidecarStatus {
  running: boolean;
  pid: number | null;
  engine_url: string;
}

export interface AppInfo {
  name: string;
  version: string;
}

export interface BrandKitConfig {
  caption_style: CaptionStyle;
  accent_color: string;
  primary_color: string;
  font_family: string;
  font_size: number;
  position: "bottom" | "center";
}

export interface UserSettings {
  gemini_api_key: string;
  gemini_model: string;
  openai_api_key: string;
  llm_base_url: string;
  llm_provider: "gemini" | "openai_compatible";
  whisper_model: string;
  whisper_device: string;
  whisper_compute_type: string;
  target_clip_count: number;
  min_clip_seconds: number;
  max_clip_seconds: number;
  default_export_dir: string;
  brand_kit: BrandKitConfig;
}

export interface SettingsResponse {
  settings: UserSettings;
  gemini_key_configured: boolean;
  openai_key_configured: boolean;
}

export interface JobResponse {
  job_id: string;
  project_id: string;
  kind: string;
  status: string;
}

export interface JobEvent {
  type: "job_started" | "job_progress" | "job_completed" | "job_failed" | "job_status";
  job_id: string;
  project_id: string;
  kind: string;
  status: "queued" | "running" | "completed" | "failed";
  stage: string;
  progress: number;
  message: string;
  error: string | null;
  clip_id: string | null;
}

export interface ExportResponse {
  export_dir: string;
  exported_files: string[];
}
