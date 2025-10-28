use crate::state::AppState;
use serde::{Deserialize, Serialize};
use std::process::Stdio;
use tokio::{io::{AsyncBufReadExt, AsyncWriteExt, BufReader}, process::Command, sync::Mutex as AsyncMutex};
use std::sync::Arc;
use once_cell::sync::Lazy;
use uuid::Uuid;

#[derive(Debug, Serialize, Deserialize)]
#[serde(rename_all = "camelCase")]
pub struct PythonRequest {
  pub id: String,
  pub action: String,
  pub payload: serde_json::Value,
}

#[derive(Debug, Serialize, Deserialize)]
#[serde(rename_all = "camelCase")]
pub struct PythonResponse {
  pub id: String,
  pub success: bool,
  #[serde(skip_serializing_if = "Option::is_none")] pub data: Option<serde_json::Value>,
  #[serde(skip_serializing_if = "Option::is_none")] pub error: Option<String>,
}

pub struct PythonProcess {
  pub child: tokio::process::Child,
  pub stdin: tokio::process::ChildStdin,
  pub stdout: tokio::process::ChildStdout,
}

#[derive(Default, Clone)]
pub struct PyManager {
  inner: Arc<AsyncMutex<Option<PythonProcess>>>,
}

impl PyManager {
  pub fn new() -> Self { Self { inner: Arc::new(AsyncMutex::new(None)) } }
}

static GLOBAL_MANAGER: Lazy<PyManager> = Lazy::new(|| PyManager::new());

pub async fn start_backend(_state: &AppState) -> Result<(), String> {
  let mut guard = GLOBAL_MANAGER.inner.lock().await;
  if guard.is_some() {
    return Ok(());
  }

  // Compute app root as parent of src-tauri at compile-time
  let app_root = std::path::Path::new(env!("CARGO_MANIFEST_DIR"))
    .parent()
    .ok_or_else(|| "Failed to determine app root".to_string())?
    .to_path_buf();
  
  // Go up one more level to project root (app is a subdirectory)
  let project_root = app_root.parent()
    .ok_or_else(|| "Failed to determine project root".to_string())?
    .to_path_buf();
  
  let script_path = project_root.join("backend/main/ipc_server.py");

  // Use virtual environment Python executable from backend
  let venv_python = project_root.join("backend/venv/bin/python");
  let python_cmd = if venv_python.exists() {
    venv_python.to_string_lossy().to_string()
  } else {
    "python3".to_string()
  };

  let mut cmd = Command::new(&python_cmd);
  cmd.arg(&script_path)
    .current_dir(&project_root.join("backend"))  // Run from backend directory for config.yaml access
    .stdin(Stdio::piped())
    .stdout(Stdio::piped())
    .stderr(Stdio::inherit());

  let mut child = cmd.spawn().map_err(|e| format!("Failed to spawn python: {e}"))?;
  let stdin = child.stdin.take().ok_or_else(|| "Failed to open stdin".to_string())?;
  let stdout = child.stdout.take().ok_or_else(|| "Failed to open stdout".to_string())?;

  *guard = Some(PythonProcess { child, stdin, stdout });

  // Optional: do a quick health check
  drop(guard);
  let _ = health_check().await; // best-effort
  Ok(())
}

pub async fn stop_backend() -> Result<(), String> {
  // Attempt a graceful shutdown first
  let _ = send_simple_action("shutdown", serde_json::Value::Null).await;

  let mut guard = GLOBAL_MANAGER.inner.lock().await;
  if let Some(mut proc) = guard.take() {
    let _ = proc.child.kill().await; // best-effort
  }
  Ok(())
}

pub async fn process_llm(payload: serde_json::Value) -> Result<serde_json::Value, String> {
  let req = PythonRequest {
    id: Uuid::new_v4().to_string(),
    action: "process_llm".to_string(),
    payload,
  };
  let resp = send_request(&GLOBAL_MANAGER, &req).await?;
  if resp.success {
    Ok(resp.data.unwrap_or_default())
  } else {
    Err(resp.error.unwrap_or_else(|| "Unknown error".into()))
  }
}

pub async fn health_check() -> Result<serde_json::Value, String> {
  send_simple_action("health", serde_json::json!({})).await
}

async fn send_simple_action(action: &str, payload: serde_json::Value) -> Result<serde_json::Value, String> {
  let req = PythonRequest {
    id: Uuid::new_v4().to_string(),
    action: action.to_string(),
    payload,
  };
  let resp = send_request(&GLOBAL_MANAGER, &req).await?;
  if resp.success {
    Ok(resp.data.unwrap_or_default())
  } else {
    Err(resp.error.unwrap_or_else(|| "Unknown error".into()))
  }
}

pub async fn send_request(manager: &PyManager, req: &PythonRequest) -> Result<PythonResponse, String> {
  let mut guard = manager.inner.lock().await;
  let proc = guard.as_mut().ok_or_else(|| "Python not running".to_string())?;

  let json = serde_json::to_string(req).map_err(|e| e.to_string())?;
  proc.stdin.write_all(json.as_bytes()).await.map_err(|e| e.to_string())?;
  proc.stdin.write_all(b"\n").await.map_err(|e| e.to_string())?;
  proc.stdin.flush().await.map_err(|e| e.to_string())?;

  let mut reader = BufReader::new(&mut proc.stdout);
  let mut line = String::new();
  reader.read_line(&mut line).await.map_err(|e| e.to_string())?;

  let resp: PythonResponse = serde_json::from_str(&line).map_err(|e| e.to_string())?;
  Ok(resp)
}
