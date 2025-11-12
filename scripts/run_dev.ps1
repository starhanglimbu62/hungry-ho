# Run the Django development server bound to all interfaces so devices on your LAN can reach it.
# Usage: Open PowerShell and run this script from the project root.

$python = "C:/Users/acer/Documents/Hungry Ho/env/Scripts/python.exe"
if (-not (Test-Path $python)) {
    Write-Host "Virtualenv python not found at $python. Falling back to 'python' in PATH." -ForegroundColor Yellow
    $python = "python"
}

Write-Host "Starting Django dev server on 0.0.0.0:8000 using $python" -ForegroundColor Green
& $python manage.py runserver 0.0.0.0:8000
