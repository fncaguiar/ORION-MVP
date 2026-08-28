# Orion Desktop Build

Empacota o Orion (FastAPI + React) como aplicativo desktop nativo `.exe`/`.msi` usando **Tauri + Nuitka**.

## Arquitetura

```
Orion.exe (Tauri/Rust)
├── Frontend: React/Vite (WebView2 nativo no Windows)
└── Sidecar: orion-backend.exe (Nuitka-compiled FastAPI + Whisper + MCP + Agentes)
```

## Pré-requisitos

| Ferramenta | Versão | Instalação |
|------------|--------|------------|
| Node.js | 18+ | `winget install OpenJS.NodeJS` |
| Rust | 1.70+ | `winget install Rustlang.Rust` |
| Python | 3.11+ | `winget install Python.Python.3.11` |
| Nuitka | latest | `pip install nuitka ordered-set` |
| GTK3 (Linux) | - | `sudo apt install libwebkit2gtk-4.1-dev` |

## Build Rápido

```bash
# Desenvolvimento (hot reload)
./build.sh dev

# Produção (gera .msi/.exe)
./build.sh prod
```

## Scripts Disponíveis

| Script | Descrição |
|--------|-----------|
| `./build.sh dev` | Dev mode (hot reload frontend + backend) |
| `./build.sh prod` | Build completo de produção (.msi/.exe) |
| `./backend/build_nuitka.sh` | Compila apenas backend (Nuitka) |
| `cd orion-frontend && npm run tauri:dev` | Tauri dev mode |
| `cd orion-frontend && npm run tauri:build` | Tauri build |

## Estrutura de Saída (Produção)

```
dist/
├── sidecar/
│   └── orion-backend.exe     # Backend Nuitka (~80-150 MB)
├── orion-1.0.0.msi           # Instalador Windows
├── orion-1.0.0.exe           # Executável portável
```

## Desenvolvimento

```bash
# Terminal 1: Frontend dev server
cd orion-frontend && npm run dev

# Terminal 2: Backend dev
python main.py

# Terminal 3: Tauri dev (opcional)
cd orion-frontend && npm run tauri:dev
```

## Configuração Tauri

- `src-tauri/tauri.conf.json` - Config principal
- `src-tauri/Cargo.toml` - Dependências Rust
- `src-tauri/src/main.rs` - Entry point Rust + sidecar management
- `src-tauri/icons/` - Ícones (icon.ico, icon.png)

## Build Backend (Nuitka)

```bash
cd backend
./build_nuitka.sh
```

Gera `../dist/sidecar/orion-backend.exe` (~80-150 MB) com:
- FastAPI + Uvicorn
- faster-whisper (STT)
- edge-tts + Piper TTS fallback
- Todos os 19 agentes + MCP + Memória
- LTO + otimizações

## Health Check

O backend expõe `GET /health` para monitoramento:
```json
{
  "status": "healthy",
  "service": "orion-backend",
  "version": "1.0.0",
  "whisper_model": "models/whisper-base",
  "agents": 19,
  "mcp_servers": ["orion-system-tools"]
}
```

## Distribuição

1. **MSI Installer** (recomendado): `target/release/bundle/msi/Orion_1.0.0.msi`
2. **Portable EXE**: `target/release/bundle/Orion.exe`
3. **Auto-updater**: Configurado via GitHub Releases (configure `tauri.conf.json` → `updater.endpoints`)

## Code Signing (Produção)

1. Obtenha certificado EV Code Signing (DigiCert/Sectigo)
2. Configure `windows.certificateThumbprint` em `tauri.conf.json`
3. `cargo tauri build` assinará automaticamente

## Troubleshooting

| Problema | Solução |
|----------|---------|
| `cargo tauri build` falha | `rustup update && cargo clean` |
| Nuitka demora muito | Use `--jobs=8` e `--lto=yes` |
| Sidecar não inicia | Verifique `orion-backend.exe` no `sidecar/` |
| WebView2 não encontrado | `winget install Microsoft.EdgeWebView2Runtime` |
| Permissão negada sidecar | `icacls orion-backend.exe /grant Everyone:RX` |

## Recursos Adicionais

- [Tauri Docs](https://tauri.app/v1/guides/)
- [Nuitka Manual](https://nuitka.net/doc/user-manual.html)
- [Tauri Updater](https://tauri.app/v1/guides/distribution/updater/)