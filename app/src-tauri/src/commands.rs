use crate::models::{ActivityLog, LlmRequest, LlmResponse};
use crate::state::AppState;
use std::time::{SystemTime, UNIX_EPOCH};
use tauri::Emitter;

fn now_iso() -> String {
    chrono::Utc::now().to_rfc3339()
}

// Get the currently active application on macOS
#[cfg(target_os = "macos")]
fn get_active_app_info() -> (String, String) {
    use std::process::Command;
    
    // Use AppleScript to get the frontmost application
    let app_name_script = r#"tell application "System Events" to get name of first application process whose frontmost is true"#;
    let window_title_script = r#"tell application "System Events" to get name of front window of (first application process whose frontmost is true)"#;
    
    let app_name = Command::new("osascript")
        .args(&["-e", app_name_script])
        .output()
        .ok()
        .and_then(|output| String::from_utf8(output.stdout).ok())
        .map(|s| s.trim().to_string())
        .unwrap_or_else(|| "Unknown".to_string());
    
    let window_title = Command::new("osascript")
        .args(&["-e", window_title_script])
        .output()
        .ok()
        .and_then(|output| String::from_utf8(output.stdout).ok())
        .map(|s| s.trim().to_string())
        .unwrap_or_default();
    
    eprintln!("Active app detected: {} - {}", app_name, window_title);
    
    (app_name, window_title)
}

#[cfg(not(target_os = "macos"))]
fn get_active_app_info() -> (String, String) {
    ("Unknown".to_string(), String::new())
}

#[tauri::command]
pub async fn capture_screen() -> Result<String, String> {
    // Capture primary screen as base64 PNG
    match crate::screenshot::capture_primary_screen_base64_png() {
        Ok(b64) => Ok(b64),
        Err(e) => Err(crate::errors::error_json("SCREENSHOT_ERROR", e)),
    }
}

#[tauri::command]
pub async fn process_with_llm(request: LlmRequest) -> Result<LlmResponse, String> {
    // Forward to Python bridge
    let payload = serde_json::json!({
        "applicationName": request.application_name,
        "windowTitle": request.window_title,
        "rawText": request.raw_text,
        "url": request.url,
        "timestamp": request.timestamp
    });
    match crate::python_bridge::process_llm(payload).await {
        Ok(data) => {
            // Expecting Python to return an object with `activity` and `processingTime`
            let activity: Option<ActivityLog> = serde_json::from_value(data.get("activity").cloned().unwrap_or(serde_json::Value::Null)).ok();
            let processing_time = data.get("processingTime").and_then(|v| v.as_u64());
            Ok(LlmResponse { success: true, activity, error: None, processing_time })
        }
        Err(err) => Ok(LlmResponse { success: false, activity: None, error: Some(err), processing_time: None })
    }
}

#[tauri::command]
pub async fn request_screen_permissions() -> Result<bool, String> {
    crate::permissions::request_screen_permissions()
}

#[tauri::command]
pub async fn save_activity(state: tauri::State<'_, AppState>, activity: ActivityLog) -> Result<String, String> {
    let mut activities = state.activities.lock().map_err(|e| e.to_string())?;
    activities.push(activity);
    Ok("saved".into())
}

#[tauri::command]
pub async fn load_activities(state: tauri::State<'_, AppState>, _filter: Option<String>) -> Result<Vec<ActivityLog>, String> {
    let activities = state.activities.lock().map_err(|e| e.to_string())?;
    Ok(activities.clone())
}

#[tauri::command]
pub async fn capture_and_process() -> Result<ActivityLog, String> {
    // 1. Capture screenshot as base64 PNG
    let image_data = match crate::screenshot::capture_primary_screen_base64_png() {
        Ok(data) => data,
        Err(e) => return Err(format!("Screenshot capture failed: {}", e)),
    };

    // 2. Get current application info
    let (app_name, window_title) = get_active_app_info();
    let now = now_iso();
    
    eprintln!("Captured app context: {} / {}", app_name, window_title);
    
    // 3. Send to Python backend for OCR + LLM processing
    let payload = serde_json::json!({
        "applicationName": app_name,
        "windowTitle": window_title,
        "rawText": "",                 // Will be filled by OCR
        "url": null,
        "timestamp": now,
        "imageData": image_data        // base64 PNG data
    });

    match crate::python_bridge::process_llm(payload).await {
        Ok(data) => {
            // Extract activity from Python response
            match serde_json::from_value::<ActivityLog>(data.get("activity").cloned().unwrap_or(serde_json::Value::Null)) {
                Ok(activity) => Ok(activity),
                Err(e) => Err(format!("Failed to parse activity from Python response: {}", e))
            }
        }
        Err(e) => Err(format!("Python backend processing failed: {}", e))
    }
}

#[tauri::command]
pub async fn check_backend_status(state: tauri::State<'_, AppState>) -> Result<serde_json::Value, String> {
    let running = *state.backend_running.lock().map_err(|e| e.to_string())?;
    let model = state.model_name.lock().map_err(|e| e.to_string())?.clone();
    Ok(serde_json::json!({ "running": running, "model": model }))
}

#[tauri::command]
pub async fn start_python_backend(app: tauri::AppHandle, state: tauri::State<'_, AppState>) -> Result<bool, String> {
    // Spawn python process
    crate::python_bridge::start_backend(&state).await?;
    {
        let mut running = state.backend_running.lock().map_err(|e| e.to_string())?;
        *running = true;
        let mut model = state.model_name.lock().map_err(|e| e.to_string())?;
        *model = Some("gpt-oss:20b".to_string());
    }
    let running = *state.backend_running.lock().map_err(|e| e.to_string())?;
    let model = state.model_name.lock().map_err(|e| e.to_string())?.clone();
    let _ = app.emit("backend_status_changed", serde_json::json!({"running": running, "model": model}));
    Ok(true)
}

#[tauri::command]
pub async fn stop_python_backend(app: tauri::AppHandle, state: tauri::State<'_, AppState>) -> Result<bool, String> {
    // Attempt to stop python process
    let _ = crate::python_bridge::stop_backend().await;
    {
        let mut running = state.backend_running.lock().map_err(|e| e.to_string())?;
        *running = false;
        let mut model = state.model_name.lock().map_err(|e| e.to_string())?;
        *model = None;
    }
    let running = *state.backend_running.lock().map_err(|e| e.to_string())?;
    let model = state.model_name.lock().map_err(|e| e.to_string())?.clone();
    let _ = app.emit("backend_status_changed", serde_json::json!({"running": running, "model": model}));
    Ok(true)
}
