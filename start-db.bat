@echo off
setlocal EnableDelayedExpansion

set "PG_BIN=C:\Users\Brandimg2go\pgsql\bin"
set "PG_DATA=C:\Users\Brandimg2go\pgsql\data"
set "PG_PORT=5433"
set "PG_LOG=C:\Users\Brandimg2go\pgsql\postgres.log"

echo [1/3] Checking PostgreSQL status on port %PG_PORT%...

if not exist "%PG_BIN%\pg_isready.exe" (
    echo [ERROR] PostgreSQL binaries not found at "%PG_BIN%".
    exit /b 1
)

if not exist "%PG_DATA%" (
    echo [ERROR] PostgreSQL data directory not found at "%PG_DATA%".
    exit /b 1
)

:: Check if PostgreSQL is already running on port 5433
"%PG_BIN%\pg_isready.exe" -h 127.0.0.1 -p %PG_PORT% -U postgres >nul 2>&1
if %ERRORLEVEL% EQU 0 (
    echo [OK] PostgreSQL is already running and accepting connections on port %PG_PORT%.
    exit /b 0
)

:: Check for stale postmaster.pid from abnormal shutdown
if exist "%PG_DATA%\postmaster.pid" (
    "%PG_BIN%\pg_ctl.exe" -D "%PG_DATA%" status >nul 2>&1
    if !ERRORLEVEL! NEQ 0 (
        echo [INFO] Cleaning stale postmaster.pid from unexpected shutdown...
        del /f /q "%PG_DATA%\postmaster.pid" >nul 2>&1
    )
)

echo Starting dedicated PostgreSQL instance on port %PG_PORT%...
"%PG_BIN%\pg_ctl.exe" -D "%PG_DATA%" -o "-p %PG_PORT%" -l "%PG_LOG%" start
if %ERRORLEVEL% NEQ 0 (
    echo [ERROR] Failed to execute pg_ctl start. Check log: "%PG_LOG%"
    exit /b 1
)

:: Wait up to 10 seconds for database readiness
echo Waiting for PostgreSQL to accept connections on port %PG_PORT%...
set /a retries=0
:WAIT_LOOP
ping 127.0.0.1 -n 2 >nul
"%PG_BIN%\pg_isready.exe" -h 127.0.0.1 -p %PG_PORT% -U postgres >nul 2>&1
if %ERRORLEVEL% EQU 0 (
    echo [OK] PostgreSQL is ready and accepting connections on port %PG_PORT%.
    exit /b 0
)

set /a retries+=1
if %retries% LSS 10 goto WAIT_LOOP

echo [ERROR] PostgreSQL did not become ready within 10 seconds.
echo Please review log file: "%PG_LOG%"
exit /b 1

