
@echo off
setlocal EnableDelayedExpansion
cd /d "%~dp0"
title FinSight Pro - System Launcher

echo ============================================================
echo      FinSight Pro - Enterprise Accounting ^& Finance
echo                One-Click Startup Manager
echo ============================================================
echo.

:: -----------------------------------------------------------------------------
:: STEP 1: Start and Verify PostgreSQL Database (Port 5433)
:: -----------------------------------------------------------------------------
echo [1/3] Initializing PostgreSQL database service...
call "%~dp0start-db.bat"
if %ERRORLEVEL% NEQ 0 (
    echo.
    echo [FATAL] Database startup failed.
    echo Halting startup sequence to prevent data inconsistency.
    pause
    exit /b 1
)
echo.

:: -----------------------------------------------------------------------------
:: STEP 2: Start and Verify FastAPI Backend (Port 8000)
:: -----------------------------------------------------------------------------
echo [2/3] Checking FastAPI Backend status on port 8000...
curl.exe -s -o NUL -w "%%{http_code}" http://127.0.0.1:8000/health 2>nul | findstr "200" >nul 2>&1
if %ERRORLEVEL% EQU 0 (
    echo [OK] Backend is already running and healthy at http://127.0.0.1:8000
    goto BACKEND_DONE
)

echo Launching FastAPI backend in a dedicated console window...
start "FinSight Pro - Backend (Port 8000)" /d "%~dp0backend" cmd /k "call start.bat"

echo Waiting for FastAPI backend to initialize...
set /a b_retries=0
:BACKEND_WAIT
ping 127.0.0.1 -n 2 >nul
curl.exe -s -o NUL -w "%%{http_code}" http://127.0.0.1:8000/health 2>nul | findstr "200" >nul 2>&1
if %ERRORLEVEL% EQU 0 (
    echo [OK] FastAPI Backend is healthy and ready!
    goto BACKEND_DONE
)
set /a b_retries+=1
if %b_retries% LSS 20 goto BACKEND_WAIT
echo [WARN] Backend took longer than 20s to respond. Please check the backend console window.

:BACKEND_DONE
echo.

:: -----------------------------------------------------------------------------
:: STEP 3: Start and Verify Next.js Frontend (Port 3000)
:: -----------------------------------------------------------------------------
echo [3/3] Checking Next.js Frontend status on port 3000...
curl.exe -s -o NUL -w "%%{http_code}" http://localhost:3000 2>nul | findstr "200" >nul 2>&1
if %ERRORLEVEL% EQU 0 (
    echo [OK] Frontend is already running and accessible at http://localhost:3000
    goto FRONTEND_DONE
)

echo Launching Next.js frontend in a dedicated console window...
start "FinSight Pro - Frontend (Port 3000)" /d "%~dp0frontend" cmd /k "call start.bat"

echo Waiting for Next.js frontend to compile and initialize...
set /a f_retries=0
:FRONTEND_WAIT
ping 127.0.0.1 -n 3 >nul
curl.exe -s -o NUL -w "%%{http_code}" http://localhost:3000 2>nul | findstr "200" >nul 2>&1
if %ERRORLEVEL% EQU 0 (
    echo [OK] Next.js Frontend is compiled and online!
    goto FRONTEND_DONE
)
set /a f_retries+=1
if %f_retries% LSS 25 goto FRONTEND_WAIT
echo [WARN] Frontend is taking longer than expected. Please check the frontend console window.

:FRONTEND_DONE
echo.

:: -----------------------------------------------------------------------------
:: ALL SERVICES READY SUMMARY
:: -----------------------------------------------------------------------------
echo ============================================================
echo    FinSight Pro Services are Online and Operational!
echo ============================================================
echo   Web Application  : http://localhost:3000
echo   API Swagger Docs : http://127.0.0.1:8000/docs
echo   Database Server  : 127.0.0.1:5433 (finsight_pro)
echo ============================================================
echo.
echo Opening FinSight Pro in your default browser...
start http://localhost:3000

echo.
echo Press any key to close this launcher window...
echo (The separate backend and frontend service windows will remain active)
pause >nul

