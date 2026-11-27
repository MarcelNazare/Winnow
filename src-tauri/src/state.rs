use std::process::Child;
use std::sync::Mutex;

#[derive(Default)]
pub struct SidecarState {
    pub child: Option<Child>,
    pub pid: Option<u32>,
}

pub struct AppState {
    pub sidecar: Mutex<SidecarState>,
}

impl Default for AppState {
    fn default() -> Self {
        Self { sidecar: Mutex::new(SidecarState::default()) }
    }
}