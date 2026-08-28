@echo off
setlocal

echo Encerrando ORION...
taskkill /FI "WINDOWTITLE eq ORION Backend*" /T /F >nul 2>&1
taskkill /FI "WINDOWTITLE eq ORION Frontend*" /T /F >nul 2>&1

REM Libera porta 8000 caso algum processo orfao tenha sobrado
for /f "tokens=5" %%p in ('netstat -ano ^| findstr :8000 ^| findstr LISTENING') do taskkill /PID %%p /F >nul 2>&1

echo ORION encerrado.
timeout /t 3 /nobreak >nul
