@echo off
title FUNDA - Fundamental Analysis API
color 0A

echo ============================================
echo   FUNDA - Starting All Services
echo ============================================
echo.

:: ---- Check MySQL ----
echo [1/4] Checking MySQL on port 3306...
netstat -ano | findstr ":3306" | findstr "LISTENING" >nul 2>nul
if %errorlevel% neq 0 (
    echo      MySQL NOT running! Please start MySQL service first.
    echo      Press any key to exit...
    pause >nul
    exit /b 1
)
echo      MySQL OK

:: ---- Check Redis ----
echo [2/4] Checking Redis on port 6379...
netstat -ano | findstr ":6379" | findstr "LISTENING" >nul 2>nul
if %errorlevel% neq 0 (
    echo      Redis NOT running! Please start Redis service first.
    echo      Press any key to exit...
    pause >nul
    exit /b 1
)
echo      Redis OK

:: ---- Run Alembic Migrations ----
echo [3/4] Running database migrations...
cd backend
python -m alembic upgrade head 2>nul
if %errorlevel% neq 0 (
    echo      Migration warning (may already be applied)
)
cd ..
echo      Migrations OK

:: ---- Start Backend ----
echo [4/4] Starting services...
echo.
echo      Starting Backend (port 8000)...
start "Backend" cmd /k "cd /d %~dp0backend && python -m uvicorn app.main:app --host 127.0.0.1 --port 8000 --reload"

:: Wait for backend to start
timeout /t 3 /nobreak >nul

:: ---- Start Frontend ----
echo      Starting Frontend (port 3000)...
start "Frontend" cmd /k "cd /d %~dp0frontend && npm run dev"

:: ---- Done ----
echo.
echo ============================================
echo   ALL SERVICES STARTED!
echo ============================================
echo.
echo   Frontend:    http://localhost:3000
echo   Backend API: http://localhost:8000
echo   API Docs:    http://localhost:8000/docs
echo.
echo   Close this window or press any key to stop all services.
pause >nul

:: ---- Stop everything ----
echo Stopping services...
taskkill /FI "WINDOWTITLE eq Backend*" /F >nul 2>nul
taskkill /FI "WINDOWTITLE eq Frontend*" /F >nul 2>nul
echo Done.
