@echo off
setlocal EnableDelayedExpansion
cd /d "%~dp0"
title FinSight Pro - Next.js Frontend (Port 3000)

echo ============================================================
echo   FinSight Pro - Next.js Frontend Application
echo   Directory : %CD%
echo   Port      : 3000
echo ============================================================

:: 1. Ensure Node.js and npm are available in PATH
where npm.cmd >nul 2>&1
if %ERRORLEVEL% NEQ 0 (
    where npm >nul 2>&1
    if %ERRORLEVEL% NEQ 0 (
        if exist "C:\Users\Brandimg2go\AppData\Local\Microsoft\WinGet\Packages\OpenJS.NodeJS.LTS_Microsoft.Winget.Source_8wekyb3d8bbwe\node-v24.20.0-win-x64\npm.cmd" (
            set "PATH=C:\Users\Brandimg2go\AppData\Local\Microsoft\WinGet\Packages\OpenJS.NodeJS.LTS_Microsoft.Winget.Source_8wekyb3d8bbwe\node-v24.20.0-win-x64;!PATH!"
            echo [OK] Added Node.js to PATH from WinGet installation directory.
        ) else (
            echo [ERROR] Node.js / npm not found in system PATH.
            pause
            exit /b 1
        )
    )
)

:: 2. Check if frontend is already running on port 3000
curl.exe -s -o NUL -w "%%{http_code}" http://localhost:3000 2>nul | findstr "200" >nul 2>&1
if %ERRORLEVEL% EQU 0 (
    echo [OK] Next.js frontend is already running and accessible at http://localhost:3000
    echo Press any key to close this window, or leave it open.
    pause
    exit /b 0
)

:: 3. Check if port 3000 is occupied by an unresponsive process
netstat -ano | findstr ":3000" | findstr "LISTENING" >nul 2>&1
if %ERRORLEVEL% EQU 0 (
    echo [WARN] Port 3000 is occupied by a process that is not responding on HTTP.
    echo If this is an old or hung Node process, please terminate it.
)

:: 4. Start Next.js Development Server
echo Starting Next.js development server on http://localhost:3000 ...
call npm.cmd run dev

if %ERRORLEVEL% NEQ 0 (
    echo.
    echo [ERROR] Next.js development server exited with error code %ERRORLEVEL%.
    pause
)
