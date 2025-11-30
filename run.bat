@echo off
REM HungryHo - Complete App Runner for Windows PowerShell
REM This script builds the frontend and starts the backend

setlocal enabledelayedexpansion

cd /d "%~dp0"

echo.
echo ========================================
echo   HungryHo - Full Stack Application
echo ========================================
echo.

REM Check if venv exists
if not exist "env\Scripts\Activate.ps1" (
    echo ERROR: Virtual environment not found at env\Scripts\Activate.ps1
    echo Please run: python -m venv env
    exit /b 1
)

REM Build frontend
echo [1/3] Building frontend...
cd frontend
call npm install --silent
if errorlevel 1 (
    echo ERROR: npm install failed
    cd ..
    exit /b 1
)

call npm run build
if errorlevel 1 (
    echo ERROR: npm build failed
    cd ..
    exit /b 1
)
cd ..
echo ✓ Frontend built successfully

echo.
echo [2/3] Activating Python virtual environment...
call env\Scripts\Activate.ps1
if errorlevel 1 (
    echo ERROR: Could not activate venv
    exit /b 1
)
echo ✓ Virtual environment activated

echo.
echo [3/3] Starting Django server...
echo.
echo ========================================
echo   App running at: http://localhost:8000
echo   Admin panel:    http://localhost:8000/admin
echo   API:            http://localhost:8000/api
echo ========================================
echo.

python manage.py runserver
