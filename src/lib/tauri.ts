import { invoke } from "@tauri-apps/api/core";
import type { AppInfo, SidecarStatus } from "@/types/api";

export async function getSidecarStatus(): Promise<SidecarStatus> {
  return invoke<SidecarStatus>("get_sidecar_status");
}

export async function getAppInfo(): Promise<AppInfo> {
  return invoke<AppInfo>("get_app_info");
}