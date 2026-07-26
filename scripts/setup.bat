@echo off
echo === Trading News Analyzer - Setup ===

where docker >nul 2>nul
if %errorlevel% neq 0 (
    echo Docker not found. Please install Docker Desktop.
    exit /b 1
)

if not exist .env (
    echo Creating .env from .env.example...
    copy .env.example .env
)

echo Building and starting services...
docker compose up --build -d

echo.
echo === Services Starting ===
echo Frontend: http://localhost:3000
echo Backend API: http://localhost:8000
echo API Docs: http://localhost:8000/docs
echo.
echo Waiting for services...
timeout /t 10 /nobreak >nul

echo === Setup Complete ===
echo Open http://localhost:3000 in your browser
