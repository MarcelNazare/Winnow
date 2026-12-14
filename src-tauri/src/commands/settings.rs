use serde::Serialize;
use tauri::{AppHandle, Runtime};
use crate::sidecar;

#[derive(Serialize)]
pub struct SidecarStatus {
    pub running: bool,
    pub pid: Option<u32>,
    pub engine_url: String,
}

#[tauri::command]
pub fn get_sidecar_status<R: Runtime>(app: AppHandle<R>) -> SidecarStatus {
    let (running, pid) = sidecar::status(&app);
    SidecarStatus { running, pid, engine_url: "http://127.0.0.1:8756".to_string() }
}

#[tauri::command]
pub fn open_folder(path: String) -> Result<(), String> {
    #[cfg(target_os = "windows")]
    {
        std::process::Command::new("explorer")
            .arg(&path)
            .spawn()
            .map_err(|e| format!("Failed to open folder: {e}"))?;
    }
    #[cfg(target_os = "macos")]
    {
        std::process::Command::new("open")
            .arg(&path)
            .spawn()
            .map_err(|e| format!("Failed to open folder: {e}"))?;
    }
    #[cfg(target_os = "linux")]
    {
        std::process::Command::new("xdg-open")
            .arg(&path)
            .spawn()
            .map_err(|e| format!("Failed to open folder: {e}"))?;
    }
    Ok(())
}