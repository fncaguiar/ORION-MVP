@echo off
setlocal
cd /d "%~dp0"

echo Iniciando ORION...
echo.

start "ORION Backend" cmd /k "chcp 65001 >nul && .\venv\Scripts\python.exe -u main.py"
start "ORION Frontend" cmd /k "cd /d orion-frontend && npm run dev"

timeout /t 10 /nobreak >nul
start "" http://localhost:5173

echo.
echo ORION no ar!
echo   Backend : http://localhost:8000
echo   Frontend: http://localhost:5173
echo.
echo Para encerrar, feche as duas janelas (ou use stop_orion.cmd).
echo.
pause
