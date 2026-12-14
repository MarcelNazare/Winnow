use std::process::{Command, Stdio};
use tauri::{AppHandle, Manager, Runtime};
use crate::error::{AppError, AppResult};
use crate::paths;
use crate::state::AppState;

pub fn spawn_if_needed<R: Runtime>(app: &AppHandle<R>) -> AppResult<()> {
    let dev = std::env::var("WINNOW_DEV").ok().as_deref() == Some("1");
    if dev {
        log::info!("WINNOW_DEV=1 - skipping sidecar spawn (expect external engine on :8756)");
        return Ok(());
    }
    spawn(app)
}

fn spawn<R: Runtime>(app: &AppHandle<R>) -> AppResult<()> {
    let exe_name = if cfg!(windows) { "winnow-engine.exe" } else { "winnow-engine" };
    let resource_dir = paths::resource_dir(app)?;

    // On Windows, resource_dir() may return a verbatim path (\\?\C:\...).
    // Command::new tolerates it, but downstream tools in the chain (the
    // PyInstaller bootstrap, AV hooks) sometimes do not. Strip the prefix
    // with dunce::simplified so everything sees a plain path.
    #[cfg(windows)]
    let resource_dir = dunce::simplified(&resource_dir).to_path_buf();

    let exe_path = resource_dir.join("python-engine").join(exe_name);
    log::info!("sidecar path: {}", exe_path.display());
    log::info!("sidecar exists: {}", exe_path.exists());
    if !exe_path.exists() {
        return Err(AppError::Sidecar(format!(
            "sidecar not found at {} (resource_dir={})",
            exe_path.display(),
            resource_dir.display()
        )));
    }

    let mut cmd = Command::new(&exe_path);
    cmd.env("WINNOW_ENGINE_HOST", "127.0.0.1");
    cmd.env("WINNOW_ENGINE_PORT", "8756");

    let ffmpeg_name = if cfg!(windows) { "ffmpeg.exe" } else { "ffmpeg" };
    let ffmpeg_path = resource_dir.join("ffmpeg").join(ffmpeg_name);
    log::info!(
        "ffmpeg path: {} (exists={})",
        ffmpeg_path.display(),
        ffmpeg_path.exists()
    );
    if ffmpeg_path.exists() {
        cmd.env("WINNOW_FFMPEG_PATH", &ffmpeg_path);
    }

    // Pipe the child's stdout+stderr to a log file so crashes are visible
    // after the app exits.
    if let Ok(log_dir) = app.path().app_log_dir() {
        let _ = std::fs::create_dir_all(&log_dir);
        let log_path = log_dir.join("sidecar.log");
        if let Ok(file) = std::fs::File::create(&log_path) {
            log::info!("sidecar output -> {}", log_path.display());
            if let Ok(file2) = file.try_clone() {
                cmd.stdout(Stdio::from(file));
                cmd.stderr(Stdio::from(file2));
            }
        }
    }

    #[cfg(windows)]
    {
        use std::os::windows::process::CommandExt;
        const CREATE_NO_WINDOW: u32 = 0x0800_0000;
        cmd.creation_flags(CREATE_NO_WINDOW);
    }

    let child = cmd.spawn().map_err(|e| {
        AppError::Sidecar(format!("spawn failed ({}): {e}", exe_path.display()))
    })?;
    let pid = child.id();

    let state = app.state::<AppState>();
    let mut guard = state
        .sidecar
        .lock()
        .map_err(|_| AppError::Sidecar("sidecar lock poisoned".into()))?;
    guard.pid = Some(pid);
    guard.child = Some(child);
    log::info!("spawned sidecar pid={pid}");
    Ok(())
}

pub fn shutdown<R: Runtime>(app: &AppHandle<R>) {
    let state = match app.try_state::<AppState>() {
        Some(s) => s,
        None => return,
    };
    let mut guard = match state.sidecar.lock() {
        Ok(g) => g,
        Err(_) => return,
    };
    if let Some(mut child) = guard.child.take() {
        log::info!("killing sidecar pid={}", child.id());
        let _ = child.kill();
        let _ = child.wait();
    }
    guard.pid = None;
}

pub fn status<R: Runtime>(app: &AppHandle<R>) -> (bool, Option<u32>) {
    let state = match app.try_state::<AppState>() {
        Some(s) => s,
        None => return (false, None),
    };
    // Bind the match result to a local so the MutexGuard temporary drops
    // at the end of the `let`, before `state` goes out of scope. A tail
    // `match` here would keep the guard alive past `state` and fail to
    // compile with E0597.
    let result = match state.sidecar.lock() {
        Ok(g) => (g.pid.is_some(), g.pid),
        Err(_) => (false, None),
    };
    result
}