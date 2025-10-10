// Learn more about Tauri commands at https://tauri.app/develop/calling-rust/
mod models;
mod state;
mod commands;
mod screenshot;
mod python_bridge;
mod permissions;
mod errors;

use state::AppState;

#[cfg_attr(mobile, tauri::mobile_entry_point)]
pub fn run() {
    let app_state = AppState::new();

    tauri::Builder::default()
        .manage(app_state)
        .plugin(tauri_plugin_opener::init())
        .invoke_handler(tauri::generate_handler![
            commands::capture_screen,
            commands::process_with_llm,
            commands::request_screen_permissions,
            commands::save_activity,
            commands::load_activities,
            commands::capture_and_process,
            commands::check_backend_status,
            commands::start_python_backend,
            commands::stop_python_backend,
        ])
        .run(tauri::generate_context!())
        .expect("error while running tauri application");
}
