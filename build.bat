@echo off
REM Build completo do Orion Desktop (Windows)
REM Uso: build.bat [dev|prod]

@echo off
setlocal enabledelayedexpansion

set MODE=%1
if "%MODE%"=="" set MODE=prod

set PROJECT_ROOT=%CD%
set FRONTEND_DIR=%PROJECT_ROOT%\orion-frontend
set BACKEND_DIR=%PROJECT_ROOT%\backend
set TAURI_DIR=%PROJECT_ROOT%\src-tauri

echo ==========================================
echo Orion Desktop Build - Modo: %MODE%
echo ==========================================

REM Verifica dependências
where node >nul 2>&1 || (echo ERRO: node nao encontrado & exit /b 1)
where npm >nul 2>&1 || (echo ERRO: npm nao encontrado & exit /b 1)
where cargo >nul 2>&1 || (echo ERRO: cargo nao encontrado & exit /b 1)
where rustc >nul 2>&1 || (echo ERRO: rustc nao encontrado & exit /b 1)
where nuitka >nul 2>&1 || (echo ERRO: nuitka nao encontrado & pip install nuitka & exit /b 1)

echo Todas as dependencias encontradas.

REM Build Frontend
echo.
echo ==========================================
echo Building Frontend (Vite + React)
echo ==========================================
pushd "%FRONTEND_DIR%"
echo Diretorio atual: %CD%
if "%MODE%"=="dev" (
    echo Modo desenvolvimento - pulando build
) else (
    echo Instalando dependencias...
    npm ci --prefix "%FRONTEND_DIR%"
    echo Buildando para producao...
    npm run build --prefix "%FRONTEND_DIR%"
    echo Frontend buildado em: dist/
)
popd

REM Build Backend (Nuitka)
echo.
echo ==========================================
echo Building Backend (Nuitka)
echo ==========================================
cd /d "%PROJECT_ROOT%\backend"
call build_nuitka.bat

REM Build Tauri
echo.
echo ==========================================
echo Building Tauri App
echo ==========================================
cd /d "%~dp0src-tauri"
if "%MODE%"=="dev" (
    echo Modo desenvolvimento - cargo tauri dev
    cargo tauri dev
) else (
    echo Buildando para producao...
    cargo tauri build
    
    echo.
    echo Artefatos gerados:
    dir /b target\release\bundle\*.msi 2>nul
    dir /b target\release\bundle\*.exe 2>nul
)

echo.
echo ==========================================
echo Build concluido com sucesso!
echo ==========================================
if "%MODE%"=="prod" (
    echo.
    echo Artefatos de producao:
    dir /b target\release\bundle\ 2>nul
)