@echo off
setlocal EnableDelayedExpansion
cd /d "%~dp0"
title FinSight Pro - FastAPI Backend (Port 8000)

echo ============================================================
echo   FinSight Pro - FastAPI Backend Server
echo   Directory : %CD%
echo   Port      : 8000
echo ============================================================

:: 1. Detect Python Virtual Environment (.venv or venv)
set "PYTHON_EXE="
if exist "%~dp0.venv\Scripts\python.exe" (
    set "PYTHON_EXE=%~dp0.venv\Scripts\python.exe"
    set "VENV_DIR=%~dp0.venv"
) else if exist "%~dp0venv\Scripts\python.exe" (
    set "PYTHON_EXE=%~dp0venv\Scripts\python.exe"
    set "VENV_DIR=%~dp0venv"
) else (
    echo [ERROR] Virtual environment not found in backend\.venv or backend\venv.
    echo Please ensure the backend virtual environment is created.
    pause
    exit /b 1
)

echo [OK] Using Python virtual environment: !VENV_DIR!

:: 2. Check if backend is already listening and healthy
curl.exe -s -o NUL -w "%%{http_code}" http://127.0.0.1:8000/health 2>nul | findstr "200" >nul 2>&1
if %ERRORLEVEL% EQU 0 (
    echo [OK] FastAPI backend is already running and healthy at http://127.0.0.1:8000
    echo Press any key to close this window, or leave it open.
    pause
    exit /b 0
)

:: 3. Check if port 8000 is occupied by an unresponsive process
netstat -ano | findstr ":8000" | findstr "LISTENING" >nul 2>&1
if %ERRORLEVEL% EQU 0 (
    echo [WARN] Port 8000 is occupied by a process that is not responding on /health.
    echo If this is an old or hung uvicorn process, please terminate it.
)

:: 4. Start Uvicorn Server
echo Starting Uvicorn on http://127.0.0.1:8000 ...
"%PYTHON_EXE%" -m uvicorn app.main:app --host 127.0.0.1 --port 8000 --reload

if %ERRORLEVEL% NEQ 0 (
    echo.
    echo [ERROR] Backend server stopped unexpectedly with error code %ERRORLEVEL%.
    pause
)
