use std::path::PathBuf;
use tauri::{AppHandle, Manager, Runtime};
use crate::error::{AppError, AppResult};

pub fn projects_dir<R: Runtime>(app: &AppHandle<R>) -> AppResult<PathBuf> {
    let base = app.path().app_data_dir()
        .map_err(|e| AppError::Other(format!("no app data dir: {e}")))?;
    let dir = base.join("projects");
    std::fs::create_dir_all(&dir)?;
    Ok(dir)
}

pub fn resource_dir<R: Runtime>(app: &AppHandle<R>) -> AppResult<PathBuf> {
    app.path().resource_dir()
        .map_err(|e| AppError::Other(format!("no resource dir: {e}")))
}