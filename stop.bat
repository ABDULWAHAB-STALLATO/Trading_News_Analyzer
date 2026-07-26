@echo off
title Stop Trading News Analyzer
color 0C

echo ============================================================
echo    Stopping Trading News Analyzer...
echo ============================================================
echo.

echo [1/2] Stopping Backend (port 8000)...
for /f "tokens=5" %%a in ('netstat -ano ^| findstr ":8000.*LISTENING"') do (
    echo       Killing PID %%a
    taskkill /PID %%a /F >nul 2>&1
)
echo       Done.

echo [2/2] Stopping Frontend (port 3000)...
for /f "tokens=5" %%a in ('netstat -ano ^| findstr ":3000.*LISTENING"') do (
    echo       Killing PID %%a
    taskkill /PID %%a /F >nul 2>&1
)
echo       Done.

echo.
echo ============================================================
echo    All services stopped. MySQL and Redis are still running.
echo ============================================================
echo.
pause
