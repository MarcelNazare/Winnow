use std::process::{Command, Stdio};
use tauri::{AppHandle, Manager, Runtime};

use crate::error::{AppError, AppResult};
use crate::paths;
use crate::state::AppState;

#[cfg(windows)]
fn attach_to_kill_on_close_job(child: &std::process::Child) -> Option<crate::state::JobHandle> {
    use std::os::windows::io::AsRawHandle;
    use windows_sys::Win32::Foundation::{CloseHandle, HANDLE};
    use windows_sys::Win32::System::JobObjects::{
        AssignProcessToJobObject, CreateJobObjectW, JobObjectExtendedLimitInformation,
        SetInformationJobObject, JOBOBJECT_EXTENDED_LIMIT_INFORMATION,
        JOB_OBJECT_LIMIT_KILL_ON_JOB_CLOSE,
    };

    unsafe {
        let job: HANDLE = CreateJobObjectW(std::ptr::null(), std::ptr::null());
        if job.is_null() {
            log::warn!("CreateJobObjectW failed");
            return None;
        }

        let mut info: JOBOBJECT_EXTENDED_LIMIT_INFORMATION = std::mem::zeroed();
        info.BasicLimitInformation.LimitFlags = JOB_OBJECT_LIMIT_KILL_ON_JOB_CLOSE;

        let ok = SetInformationJobObject(
            job,
            JobObjectExtendedLimitInformation,
            &info as *const _ as *const _,
            std::mem::size_of::<JOBOBJECT_EXTENDED_LIMIT_INFORMATION>() as u32,
        );
        if ok == 0 {
            log::warn!("SetInformationJobObject failed");
            CloseHandle(job);
            return None;
        }

        let proc_handle = child.as_raw_handle() as HANDLE;
        if AssignProcessToJobObject(job, proc_handle) == 0 {
            log::warn!("AssignProcessToJobObject failed (pid={})", child.id());
            CloseHandle(job);
            return None;
        }

        Some(crate::state::JobHandle(job))
    }
}

#[cfg(windows)]
fn kill_process_tree(pid: u32) {
    let mut cmd = Command::new("taskkill");
    cmd.args(["/PID", &pid.to_string(), "/T", "/F"])
        .stdout(Stdio::null())
        .stderr(Stdio::null());
    {
        use std::os::windows::process::CommandExt;
        const CREATE_NO_WINDOW: u32 = 0x0800_0000;
        cmd.creation_flags(CREATE_NO_WINDOW);
    }
    let _ = cmd.status();
}

pub fn spawn_if_needed<R: Runtime>(app: &AppHandle<R>) -> AppResult<()> {
    let dev = std::env::var("WINNOW_DEV").ok().as_deref() == Some("1");
    if dev {
        log::info!("WINNOW_DEV=1 - skipping sidecar spawn (expect external engine on :8756)");
        return Ok(());
    }
    spawn(app)
}

fn spawn<R: Runtime>(app: &AppHandle<R>) -> AppResult<()> {
    let exe_name = if cfg!(windows) {
        "winnow-engine.exe"
    } else {
        "winnow-engine"
    };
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
    cmd.env("PYTHONUNBUFFERED", "1");
    cmd.env("WINNOW_PARENT_PID", std::process::id().to_string());

    let ffmpeg_name = if cfg!(windows) {
        "ffmpeg.exe"
    } else {
        "ffmpeg"
    };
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
        if let Ok(file) = std::fs::OpenOptions::new()
            .create(true)
            .append(true)
            .open(&log_path)
        {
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

    #[cfg(windows)]
    let job = attach_to_kill_on_close_job(&child);

    let state = app.state::<AppState>();
    let mut guard = state
        .sidecar
        .lock()
        .map_err(|_| AppError::Sidecar("sidecar lock poisoned".into()))?;
    guard.pid = Some(pid);
    guard.child = Some(child);
    #[cfg(windows)]
    {
        guard.job = job;
    }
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
        let pid = child.id();
        log::info!("stopping sidecar pid={pid}");
        #[cfg(windows)]
        kill_process_tree(pid);
        let _ = child.kill();
        let _ = child.wait();
    }

    #[cfg(windows)]
    {
        guard.job = None;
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
