use std::path::PathBuf;
use tauri::{AppHandle, Manager, Runtime};
use crate::error::{AppError, AppResult};

pub fn resource_dir<R: Runtime>(app: &AppHandle<R>) -> AppResult<PathBuf> {
    app.path().resource_dir()
        .map_err(|e| AppError::Other(format!("no resource dir: {e}")))
}