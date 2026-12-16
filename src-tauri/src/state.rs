#[cfg(windows)]
use std::ffi::c_void;
use std::process::Child;
use std::sync::Mutex;

#[cfg(windows)]
pub struct JobHandle(pub *mut c_void);

#[cfg(windows)]
impl Drop for JobHandle {
    fn drop(&mut self) {
        if !self.0.is_null() {
            unsafe {
                windows_sys::Win32::Foundation::CloseHandle(self.0);
            }
        }
    }
}

// Raw Win32 HANDLE is Send/Sync across threads when guarded by a Mutex.
#[cfg(windows)]
unsafe impl Send for JobHandle {}
#[cfg(windows)]
unsafe impl Sync for JobHandle {}

#[derive(Default)]
pub struct SidecarState {
    pub child: Option<Child>,
    pub pid: Option<u32>,
    #[cfg(windows)]
    pub job: Option<JobHandle>,
}

pub struct AppState {
    pub sidecar: Mutex<SidecarState>,
}

impl Default for AppState {
    fn default() -> Self {
        Self {
            sidecar: Mutex::new(SidecarState::default()),
        }
    }
}
