@echo off
title VideoSnap — Local Video Downloader
echo.
echo   VideoSnap — YouTube ^& Instagram Downloader
echo   ============================================
echo.

where python >nul 2>&1
if %errorlevel% neq 0 (
    echo   ERROR: Python not found. Install from https://python.org
    pause
    exit /b 1
)

echo   Installing dependencies...
pip install -q -r requirements.txt

if %errorlevel% neq 0 (
    echo   ERROR: Failed to install dependencies.
    pause
    exit /b 1
)

echo   Starting VideoSnap at http://localhost:8080
echo   Downloads saved to: %USERPROFILE%\Downloads\VideoDownloader\
echo.
echo   Opening browser...
timeout /t 2 /nobreak > nul
start http://localhost:8080

python app.py
pause
