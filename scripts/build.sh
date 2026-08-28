#!/bin/bash
# Build completo do Orion Desktop
# Uso: ./build.sh [dev|prod]

set -e

MODE="${1:-prod}"
PROJECT_ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
FRONTEND_DIR="$PROJECT_ROOT/orion-frontend"
BACKEND_DIR="$PROJECT_ROOT/backend"
TAURI_DIR="$PROJECT_ROOT/src-tauri"
DIST_DIR="$PROJECT_ROOT/dist"

echo "=========================================="
echo "Orion Desktop Build - Modo: $MODE"
echo "=========================================="

# Verifica dependências
check_deps() {
    echo "Verificando dependências..."
    
    for cmd in node npm cargo rustc nuitka; do
        if ! command -v $cmd &> /dev/null; then
            echo "ERRO: $cmd não encontrado. Instale antes de continuar."
            exit 1
        fi
    done
    
    echo "Todas as dependências encontradas."
}

# Build do Frontend
build_frontend() {
    echo ""
    echo "=========================================="
    echo "Building Frontend (Vite + React)"
    echo "=========================================="
    
    cd "$FRONTEND_DIR"
    
    if [ "$MODE" = "dev" ]; then
        echo "Modo desenvolvimento - pulando build"
        return
    fi
    
    echo "Instalando dependências..."
    npm ci
    
    echo "Buildando para produção..."
    npm run build
    
    echo "Frontend buildado em: dist/"
}

# Build do Backend (Nuitka)
build_backend() {
    echo ""
    echo "=========================================="
    echo "Building Backend (Nuitka)"
    echo "=========================================="
    
    cd "$BACKEND_DIR"
    chmod +x build_nuitka.sh
    ./build_nuitka.sh
}

# Build do Tauri
build_tauri() {
    echo ""
    echo "=========================================="
    echo "Building Tauri App"
    echo "=========================================="
    
    cd "$TAURI_DIR"
    
    if [ "$MODE" = "dev" ]; then
        echo "Modo desenvolvimento - cargo tauri dev"
        cargo tauri dev
    else
        echo "Buildando para produção..."
        cargo tauri build
        
        echo ""
        echo "Artefatos gerados:"
        find target/release/bundle -name "*.msi" -o -name "*.exe" 2>/dev/null | head -10
    fi
}

# Função principal
main() {
    check_deps
    
    if [ "$MODE" = "dev" ]; then
        echo "Modo DESENVOLVIMENTO"
        build_frontend
        build_backend
        build_tauri
    else
        echo "Modo PRODUÇÃO"
        build_frontend
        build_backend
        build_tauri
    fi
    
    echo ""
    echo "=========================================="
    echo "Build $MODE concluído com sucesso!"
    echo "=========================================="
    
    if [ "$MODE" = "prod" ]; then
        echo ""
        echo "Artefatos de produção:"
        ls -la "$PROJECT_ROOT/target/release/bundle/" 2>/dev/null || true
    fi
}

main "$@"