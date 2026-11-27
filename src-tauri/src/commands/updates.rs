use serde::Serialize;

#[derive(Serialize)]
pub struct AppInfo {
    pub name: String,
    pub version: String,
}

#[tauri::command]
pub fn get_app_info() -> AppInfo {
    AppInfo { name: "Winnow".to_string(), version: env!("CARGO_PKG_VERSION").to_string() }
}