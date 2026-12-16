mod commands;
mod error;
mod events;
mod paths;
mod sidecar;
mod state;

use state::AppState;

pub fn run() {
    env_logger::Builder::from_env(
        env_logger::Env::default().default_filter_or("winnow=info,tauri=warn"),
    )
    .init();

    let app = tauri::Builder::default()
        .plugin(tauri_plugin_shell::init())
        .plugin(tauri_plugin_dialog::init())
        .plugin(tauri_plugin_process::init())
        .plugin(tauri_plugin_updater::Builder::new().build())
        .manage(AppState::default())
        .invoke_handler(tauri::generate_handler![
            commands::settings::get_sidecar_status,
            commands::settings::open_folder,
            commands::updates::get_app_info,
        ])
        .setup(|app| {
            let handle = app.handle().clone();
            if let Err(e) = sidecar::spawn_if_needed(&handle) {
                log::error!("sidecar spawn failed: {e}");
            }
            Ok(())
        })
        .build(tauri::generate_context!())
        .expect("error while building Winnow");

    app.run(|app_handle, event| match event {
        tauri::RunEvent::ExitRequested { .. } | tauri::RunEvent::Exit => {
            sidecar::shutdown(app_handle);
        }
        _ => {}
    });
}