@echo off
setlocal
cd /d "%~dp0"

if not exist ".p7env\Scripts\python.exe" (
  echo P7 environment is missing. Create it first - see README.md, section 4.
  pause
  exit /b 1
)

set "MODE=quick"
if /I "%~1"=="full" set "MODE=full"

echo Starting local dashboard at http://127.0.0.1:8080/
start "P7 Dashboard Server" /min ".p7env\Scripts\python.exe" dashboard\dashboard_server.py
timeout /t 1 /nobreak >nul
start "" http://127.0.0.1:8080/

echo Running P7 %MODE% pipeline. The dashboard updates automatically when it finishes.
".p7env\Scripts\python.exe" dashboard\dashboard_pipeline.py %MODE%
pause
