@echo off
chcp 65001 >nul
cd /d "%~dp0"
title YT Clip Studio — Установка и запуск

echo ==========================================
echo      YT Clip Studio (Desktop Setup)
echo ==========================================

:: Проверка настоящего Python 3.10+ (отсеиваем пустышку Windows Store)
python -c "import sys; sys.exit(0 if sys.version_info >= (3,10) else 1)" >nul 2>nul
if errorlevel 1 (
    echo [!] Python 3.10+ не найден. Пробуем установить автоматически через winget...
    where winget >nul 2>nul
    if errorlevel 1 (
        echo [Ошибка] Установите Python 3.14 вручную с https://www.python.org/downloads/
        echo При установке поставьте галочку "Add python.exe to PATH".
        pause
        exit /b 1
    )
    winget install --id Python.Python.3.14 -e --scope user --accept-package-agreements --accept-source-agreements
    echo.
    echo [Готово] Если Python только что установился — просто запустите start.bat еще раз.
    pause
    exit /b 0
)

if not exist ".venv\Scripts\python.exe" (
    echo [1/4] Создание виртуального окружения .venv...
    python -m venv .venv
    if errorlevel 1 (
        echo [Ошибка] Не удалось создать .venv.
        pause
        exit /b 1
    )
)

call ".venv\Scripts\activate.bat"

python -c "import fastapi, uvicorn, yt_dlp, webview, static_ffmpeg" >nul 2>nul
if errorlevel 1 (
    echo [2/4] Установка библиотек ^(FastAPI, yt-dlp, Deno, pywebview, static-ffmpeg^)...
    python -m pip install --upgrade pip
    pip install -r requirements.txt
    if errorlevel 1 goto install_err
) else (
    echo [2/4] Все библиотеки установлены.
)

:: Если FFmpeg нет в PATH — автоматически скачиваем готовые ffmpeg.exe и ffprobe.exe
where ffmpeg >nul 2>nul
if errorlevel 1 (
    echo [3/4] Проверка/загрузка встроенного FFmpeg...
    python -c "import static_ffmpeg; static_ffmpeg.add_paths(weak=True)"
) else (
    echo [3/4] FFmpeg найден в системе.
)

echo [4/4] Запуск приложения...
python desktop.py --create-shortcut

start "" ".venv\Scripts\pythonw.exe" "%~dp0desktop.py"
exit /b 0

:install_err
echo [Ошибка] Не удалось установить зависимости.
pause
exit /b 1