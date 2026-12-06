@echo off
setlocal
cd /d "%~dp0"
set "VENV_PY="
if exist "backend\.venv\Scripts\python.exe" set "VENV_PY=.venv\Scripts\python.exe"
if not defined VENV_PY if exist "backend\venv\Scripts\python.exe" set "VENV_PY=venv\Scripts\python.exe"
if not defined VENV_PY (
 echo Setup is required first. Run SETUP_WINDOWS.ps1 using PowerShell.
 pause
 exit /b 1
)
if not exist "frontend-html\node_modules" (
 echo Frontend setup is required first. Run SETUP_WINDOWS.ps1 using PowerShell.
 pause
 exit /b 1
)
start "Agrivision Django Backend" /D "%~dp0backend" cmd /k "%VENV_PY% manage.py runserver 127.0.0.1:8000"
start "Agrivision Frontend" /D "%~dp0frontend-html" cmd /k "npm.cmd run dev"
echo Two server windows started. Visit http://127.0.0.1:5173
pause
