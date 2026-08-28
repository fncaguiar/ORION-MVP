// Prevents an extra console window on Windows in release
#![cfg_attr(not(debug_assertions), windows_subsystem = "windows")]

use std::sync::Arc;
use std::time::Duration;
use tauri::{Manager, State};
use tauri_plugin_shell::ShellExt;
use tokio::sync::Mutex;
use tracing::{error, info};

struct BackendProcess {
    child: Arc<Mutex<Option<tauri_plugin_shell::process::CommandChild>>>,
}

#[tauri::command]
async fn start_backend(
    app: tauri::AppHandle,
    state: State<'_, BackendProcess>,
) -> Result<String, String> {
    let mut child_lock = state.child.lock().await;

    if child_lock.is_some() {
        return Ok("Backend já está rodando".to_string());
    }

    let (mut _rx, child) = app
        .shell()
        .sidecar("orion-backend")
        .map_err(|e| format!("Erro ao resolver sidecar: {}", e))?
        .spawn()
        .map_err(|e| format!("Erro ao iniciar backend: {}", e))?;

    info!("Backend sidecar iniciado (pid: {})", child.pid());
    *child_lock = Some(child);

    // Aguarda backend subir
    tokio::time::sleep(Duration::from_secs(3)).await;

    Ok("Backend iniciado em http://localhost:8000".to_string())
}

#[tauri::command]
async fn stop_backend(state: State<'_, BackendProcess>) -> Result<String, String> {
    let mut child_lock = state.child.lock().await;

    if let Some(child) = child_lock.take() {
        child
            .kill()
            .map_err(|e| format!("Erro ao parar backend: {}", e))?;
        Ok("Backend parado".to_string())
    } else {
        Ok("Backend não estava rodando".to_string())
    }
}

#[tauri::command]
async fn check_backend_health() -> Result<bool, String> {
    let client = reqwest::Client::new();
    match client
        .get("http://localhost:8000/health")
        .timeout(Duration::from_secs(2))
        .send()
        .await
    {
        Ok(resp) => Ok(resp.status().is_success()),
        Err(_) => Ok(false),
    }
}

fn main() {
    tracing_subscriber::fmt()
        .with_env_filter(tracing_subscriber::EnvFilter::from_default_env())
        .init();

    tauri::Builder::default()
        .plugin(tauri_plugin_shell::init())
        .manage(BackendProcess {
            child: Arc::new(Mutex::new(None)),
        })
        .invoke_handler(tauri::generate_handler![
            start_backend,
            stop_backend,
            check_backend_health
        ])
        .setup(|app| {
            let app_handle = app.handle().clone();

            // Inicia backend automaticamente
            tauri::async_runtime::spawn(async move {
                tokio::time::sleep(Duration::from_secs(2)).await;
                let state = app_handle.state::<BackendProcess>();
                {
                    let mut child_lock = state.child.lock().await;
                    if child_lock.is_none() {
                        match app_handle.shell().sidecar("orion-backend") {
                            Ok(cmd) => match cmd.spawn() {
                                Ok((_rx, child)) => {
                                    info!("Backend auto-start (pid: {})", child.pid());
                                    *child_lock = Some(child);
                                }
                                Err(e) => error!("Erro ao iniciar backend: {}", e),
                            },
                            Err(e) => error!("Erro ao resolver sidecar: {}", e),
                        }
                    }
                }
            });

            Ok(())
        })
        .on_window_event(|window, event| {
            if let tauri::WindowEvent::CloseRequested { api, .. } = event {
                // Minimiza para tray em vez de fechar
                api.prevent_close();
                let _ = window.hide();
            }
        })
        .run(tauri::generate_context!())
        .expect("error running tauri application");
}
