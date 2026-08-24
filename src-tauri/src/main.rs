use tauri::{Manager, State, WindowEvent};
use tauri_plugin_shell::process::CommandEvent;
use tauri_plugin_updater::UpdaterExt;
use std::process::Stdio;
use std::sync::Arc;
use std::time::Duration;
use tokio::sync::Mutex;
use tracing::{error, info, warn};

struct BackendProcess {
    child: Arc<Mutex<Option<tokio::process::Child>>>,
}

#[tauri::command]
async fn start_backend(state: State<'_, BackendProcess>) -> Result<String, String> {
    let mut child_lock = state.child.lock().await;
    
    if child_lock.is_some() {
        return Ok("Backend já está rodando".to_string());
    }

    let sidecar_path = tauri::api::path::resolve_executable("orion-backend")
        .map_err(|e| format!("Erro ao resolver sidecar: {}", e))?;
    
    info!("Iniciando backend: {:?}", sidecar_path);

    let mut child = tokio::process::Command::new(sidecar_path)
        .stdout(Stdio::piped())
        .stderr(Stdio::piped())
        .spawn()
        .map_err(|e| format!("Erro ao iniciar backend: {}", e))?;

    *child_lock = Some(child);
    
    // Aguarda backend subir
    tokio::time::sleep(Duration::from_secs(3)).await;
    
    Ok("Backend iniciado em http://localhost:8000".to_string())
}

#[tauri::command]
async fn stop_backend(state: State<'_, BackendProcess>) -> Result<String, String> {
    let mut child_lock = state.child.lock().await;
    
    if let Some(mut child) = child_lock.take() {
        child.kill().await.map_err(|e| format!("Erro ao parar backend: {}", e))?;
        Ok("Backend parado".to_string())
    } else {
        Ok("Backend não estava rodando".to_string())
    }
}

#[tauri::command]
async fn check_backend_health() -> Result<bool, String> {
    let client = reqwest::Client::new();
    match client.get("http://localhost:8000/health").timeout(std::time::Duration::from_secs(2)).send().await {
        Ok(resp) => Ok(resp.status().is_success()),
        Err(_) => Ok(false),
    }
}

async fn setup_updater(app_handle: tauri::AppHandle) {
    if let Err(e) = app_handle.updater().check().await {
        warn!("Erro ao verificar atualizações: {}", e);
    }
}

fn main() {
    tracing_subscriber::fmt()
        .with_env_filter(tracing_subscriber::EnvFilter::from_default_env())
        .init();

    tauri::Builder::default()
        .manage(BackendProcess {
            child: Arc::new(Mutex::new(None)),
        })
        .invoke_handler(tauri::generate_handler![start_backend, stop_backend, check_backend_health])
        .setup(|app| {
            let app_handle = app.handle().clone();
            
            // Inicia backend automaticamente
            let app_handle_clone = app_handle.clone();
            tauri::async_runtime::spawn(async move {
                tokio::time::sleep(Duration::from_secs(2)).await;
                if let Err(e) = start_backend(State::new(app_handle_clone.state::<BackendProcess>())).await {
                    error!("Erro ao iniciar backend automaticamente: {}", e);
                }
            });

            // Configura atualizações periódicas
            let app_handle_updater = app_handle.clone();
            tauri::async_runtime::spawn(async move {
                let mut interval = tokio::time::interval(Duration::from_secs(3600)); // 1 hora
                loop {
                    interval.tick().await;
                    setup_updater(app_handle_updater.clone()).await;
                }
            });

            // Configura handler de eventos da janela
            let main_window = app.get_window("main").unwrap();
            let app_handle_clone = app_handle.clone();
            main_window.on_window_event(move |event| {
                if let WindowEvent::CloseRequested { api, .. } = event {
                    // Minimiza para tray em vez de fechar
                    api.prevent_close();
                    if let Some(window) = app_handle_clone.get_window("main") {
                        window.hide().unwrap();
                    }
                }
            });

            Ok(())
        })
        .on_window_event(|event| {
            if let tauri::WindowEvent::CloseRequested { api, .. } = event {
                api.prevent_close();
            }
        })
        .run(tauri::generate_context!())
        .expect("error running tauri application");
}