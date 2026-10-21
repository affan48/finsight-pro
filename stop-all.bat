@echo off
setlocal EnableDelayedExpansion
cd /d "%~dp0"
title FinSight Pro - Shutdown Manager

echo ============================================================
echo      FinSight Pro - Safe Service Shutdown Manager
echo ============================================================
echo.

:: 1. Stop Frontend on Port 3000
echo [1/3] Stopping Next.js Frontend (Port 3000)...
for /f "tokens=5" %%a in ('netstat -ano 2^>nul ^| findstr ":3000" ^| findstr "LISTENING"') do (
    echo Stopping process PID %%a on port 3000...
    taskkill /F /PID %%a >nul 2>&1
)
echo [OK] Frontend port 3000 cleared.
echo.

:: 2. Stop Backend on Port 8000
echo [2/3] Stopping FastAPI Backend (Port 8000)...
for /f "tokens=5" %%a in ('netstat -ano 2^>nul ^| findstr ":8000" ^| findstr "LISTENING"') do (
    echo Stopping process PID %%a on port 8000...
    taskkill /F /PID %%a >nul 2>&1
)
echo [OK] Backend port 8000 cleared.
echo.

:: 3. Stop PostgreSQL on Dedicated Port 5433 (Never touch 5432)
echo [3/3] Stopping PostgreSQL on port 5433...
set "PG_BIN=C:\Users\Brandimg2go\pgsql\bin"
set "PG_DATA=C:\Users\Brandimg2go\pgsql\data"

if exist "%PG_BIN%\pg_ctl.exe" (
    "%PG_BIN%\pg_ctl.exe" -D "%PG_DATA%" stop -m fast >nul 2>&1
    if %ERRORLEVEL% EQU 0 (
        echo [OK] PostgreSQL database on port 5433 stopped cleanly.
    ) else (
        echo [INFO] PostgreSQL database was not running or already stopped.
    )
)
echo.

echo ============================================================
echo   All FinSight Pro services have been safely stopped.
echo ============================================================
echo.
pause
