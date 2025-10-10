use crate::models::ActivityLog;
use std::sync::{Arc, Mutex};

#[derive(Default, Clone)]
pub struct AppState {
    pub activities: Arc<Mutex<Vec<ActivityLog>>>,
    pub backend_running: Arc<Mutex<bool>>,
    pub model_name: Arc<Mutex<Option<String>>>,
    // Python process manager (async) stored as raw pointer via Arc in a separate async mutex
    pub py_manager_present: Arc<Mutex<bool>>, // simple flag; real manager kept globally in python_bridge
}

impl AppState {
    pub fn new() -> Self {
        Self {
            activities: Arc::new(Mutex::new(Vec::new())),
            backend_running: Arc::new(Mutex::new(false)),
            model_name: Arc::new(Mutex::new(None)),
            py_manager_present: Arc::new(Mutex::new(false)),
        }
    }
}
