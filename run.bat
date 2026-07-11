@echo off
title AI Public Health Chatbot
color 0A

echo ============================================================
echo    AI PUBLIC HEALTH CHATBOT - LAUNCHER
echo ============================================================
echo.

:: Check if Python is installed
python --version >nul 2>&1
if errorlevel 1 (
    echo [ERROR] Python is not installed or not in PATH.
    echo Please install Python from https://www.python.org/downloads/
    pause
    exit /b 1
)

echo [1/4] Installing Python dependencies...
echo ----------------------------------------
cd backend
pip install -r requirements.txt
if errorlevel 1 (
    echo [ERROR] Failed to install dependencies.
    pause
    exit /b 1
)

echo.
echo [2/4] Starting Backend Server...
echo ----------------------------------------
start "Backend Server" cmd /k "echo Backend Server && echo ============================================================ && echo Press Ctrl+C to stop the server && echo ============================================================ && python run.py"

echo.
echo [3/4] Waiting for backend to start...
timeout /t 5 /nobreak >nul

echo.
echo [4/4] Opening Frontend...
echo ----------------------------------------
cd ../frontend
start "" "index.html"

echo.
echo ============================================================
echo    CHATBOT IS RUNNING!
echo ============================================================
echo.
echo    Backend:  http://localhost:8000
echo    API Docs: http://localhost:8000/docs
echo    Frontend: Check your browser
echo.
echo    Press Ctrl+C in backend window to stop
echo ============================================================

:: Open browser automatically
start http://localhost:8000

pause