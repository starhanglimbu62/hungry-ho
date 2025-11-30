#!/usr/bin/env powershell
# HungryHo - Complete App Runner for PowerShell
# Usage: .\run.ps1

Set-Location $PSScriptRoot

Write-Host ""
Write-Host "========================================" -ForegroundColor Cyan
Write-Host "  HungryHo - Full Stack Application" -ForegroundColor Cyan
Write-Host "========================================" -ForegroundColor Cyan
Write-Host ""

# Check if venv exists
if (-not (Test-Path "env\Scripts\Activate.ps1")) {
    Write-Host "ERROR: Virtual environment not found at env\Scripts\Activate.ps1" -ForegroundColor Red
    Write-Host "Please run: python -m venv env" -ForegroundColor Yellow
    exit 1
}

# Build frontend
Write-Host "[1/3] Building frontend..." -ForegroundColor Yellow
Set-Location frontend
npm install --silent 2>$null
if ($LASTEXITCODE -ne 0) {
    Write-Host "ERROR: npm install failed" -ForegroundColor Red
    Set-Location ..
    exit 1
}

npm run build
if ($LASTEXITCODE -ne 0) {
    Write-Host "ERROR: npm build failed" -ForegroundColor Red
    Set-Location ..
    exit 1
}
Set-Location ..
Write-Host "✓ Frontend built successfully" -ForegroundColor Green

# Activate venv
Write-Host ""
Write-Host "[2/3] Activating Python virtual environment..." -ForegroundColor Yellow
& .\env\Scripts\Activate.ps1
if ($LASTEXITCODE -ne 0) {
    Write-Host "ERROR: Could not activate venv" -ForegroundColor Red
    exit 1
}
Write-Host "✓ Virtual environment activated" -ForegroundColor Green

# Start server
Write-Host ""
Write-Host "[3/3] Starting Django server..." -ForegroundColor Yellow
Write-Host ""
Write-Host "========================================" -ForegroundColor Green
Write-Host "  App running at: http://localhost:8000" -ForegroundColor Green
Write-Host "  Admin panel:    http://localhost:8000/admin" -ForegroundColor Green
Write-Host "  API:            http://localhost:8000/api" -ForegroundColor Green
Write-Host "========================================" -ForegroundColor Green
Write-Host ""

& ".\env\Scripts\python.exe" manage.py runserver
