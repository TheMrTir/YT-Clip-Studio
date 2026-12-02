@echo off
chcp 65001 >nul
cd /d "%~dp0"
title YT Clip Studio — Setup & Launch

echo ==========================================
echo      YT Clip Studio (Desktop Setup)
echo ==========================================

:: Check for real Python 3.10+ (ignore Windows Store placeholder stub)
python -c "import sys; sys.exit(0 if sys.version_info >= (3,10) else 1)" >nul 2>nul
if errorlevel 1 (
    echo [!] Python 3.10+ not found. Attempting automatic install via winget...
    where winget >nul 2>nul
    if errorlevel 1 (
        echo [Error] Install Python 3.14 manually from https://www.python.org/downloads/
        echo Make sure to check "Add python.exe to PATH" during installation.
        pause
        exit /b 1
    )
    winget install --id Python.Python.3.14 -e --scope user --accept-package-agreements --accept-source-agreements
    echo.
    echo [Done] If Python was just installed, run start.bat once more.
    pause
    exit /b 0
)

if not exist ".venv\Scripts\python.exe" (
    echo [1/4] Creating virtual environment .venv...
    python -m venv .venv
    if errorlevel 1 (
        echo [Error] Failed to create .venv.
        pause
        exit /b 1
    )
)

call ".venv\Scripts\activate.bat"

python -c "import fastapi, uvicorn, yt_dlp, webview, static_ffmpeg" >nul 2>nul
if errorlevel 1 (
    echo [2/4] Installing dependencies ^(FastAPI, yt-dlp, Deno, pywebview, static-ffmpeg^)...
    python -m pip install --upgrade pip
    pip install -r requirements.txt
    if errorlevel 1 goto install_err
) else (
    echo [2/4] All dependencies are already installed.
)

:: Download built-in FFmpeg/FFprobe if not present in system PATH
where ffmpeg >nul 2>nul
if errorlevel 1 (
    echo [3/4] Checking/downloading built-in FFmpeg...
    python -c "import static_ffmpeg; static_ffmpeg.add_paths(weak=True)"
) else (
    echo [3/4] FFmpeg found in system PATH.
)

echo [4/4] Launching YT Clip Studio...
python desktop.py --create-shortcut

start "" ".venv\Scripts\pythonw.exe" "%~dp0desktop.py"
exit /b 0

:install_err
echo [Error] Failed to install dependencies.
pause
exit /b 1
