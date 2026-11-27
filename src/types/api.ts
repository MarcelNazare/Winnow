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

export interface AppInfo { name: string; version: string; }