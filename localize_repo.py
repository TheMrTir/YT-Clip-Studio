"""
Temporary one-time script to localize all repository comments, docstrings,
backend messages, and default UI language to English before publishing to GitHub.
Does NOT alter Russian/Polish UI translations inside static/app.js (I18N.ru / I18N.pl).
"""

from __future__ import annotations

import re
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent
CYRILLIC_RE = re.compile(r"[А-Яа-яЁё]")


def apply_replacements(text: str, pairs: list[tuple[str, str]]) -> str:
    for old, new in pairs:
        text = text.replace(old, new)
    return text


CONFIG_STORE_PAIRS = [
    (
        '"""\nМодуль управления конфигурацией приложения (config.json).\n"""',
        '"""\nApplication configuration manager (config.json).\n"""',
    ),
    ('"""Папка загрузок по умолчанию внутри самой папки программы."""', '"""Default download folder inside the application directory."""'),
    ('"""Потокобезопасное хранилище настроек приложения."""', '"""Thread-safe application settings store."""'),
    ('"language": "ru",', '"language": "en",'),
    ('data["language"] = "ru"', 'data["language"] = "en"'),
]

ESTIMATOR_PAIRS = [
    (
        '"""\nМодуль прогнозирования веса файла и времени скачивания до старта загрузки.\n\n'
        'Как работает оценка веса:\n'
        '1. Если в метаданных yt-dlp известен точный или примерный размер всего видео\n'
        '   (filesize / filesize_approx) и общая длительность ролика — считаем пропорцию:\n'
        '   (вес_видео + вес_аудио) * (длительность_фрагмента / длительность_видео).\n'
        '2. Если размер неизвестен, берем суммарный битрейт потоков (vbr + abr или tbr в кбит/с)\n'
        '   и умножаем на длительность отрезка.\n'
        '3. Если yt-dlp не отдал битрейт для редкого формата — используем честный эвристический\n'
        '   ориентир по разрешению (4K, 1080p, 720p и т.д.).\n"""',
        '"""\nFile size and download time estimator before starting a task.\n\n'
        'How size estimation works:\n'
        '1. If yt-dlp metadata provides exact or approximate filesize and total duration,\n'
        '   scale proportionally: (video_bytes + audio_bytes) * (clip_duration / total_duration).\n'
        '2. Otherwise, use combined stream bitrate (vbr + abr or tbr in kbps) * clip_duration.\n'
        '3. Fallback to resolution-based bitrate heuristics when metadata is missing.\n"""',
    ),
    ("# Типичные суммарные битрейты YouTube (в кбит/с) на случай отсутствия метаданных", "# Typical YouTube combined bitrates (kbps) when metadata is unavailable"),
    ('"""Форматирует байты в читаемый вид (КБ / МБ / ГБ)."""', '"""Formats bytes into a human-readable string (KB / MB / GB)."""'),
    ('return "0 МБ"', 'return "0 MB"'),
    ('return f"{mb / 1024:.2f} ГБ"', 'return f"{mb / 1024:.2f} GB"'),
    ('return f"{mb:.0f} МБ"', 'return f"{mb:.0f} MB"'),
    ('return f"{mb:.1f} МБ"', 'return f"{mb:.1f} MB"'),
    ('return f"{kb:.0f} КБ"', 'return f"{kb:.0f} KB"'),
    (
        '    """\n    Вычисляет прогноз размера файла и времени скачивания.\n\n'
        '    Параметры:\n'
        '    - clip_duration_sec: длительность скачиваемого отрезка (или всего видео), сек.\n'
        '    - total_duration_sec: полная длительность исходного видео на YouTube, сек.\n'
        '    - quality_option: словарь выбранного пресета качества из analyze_video().\n'
        '    - avg_speed_mbps: сохраненная средняя скорость интернета (МБ/с).\n'
        '    - accurate_cut: включен ли точный режим перекодировки (--force-keyframes-at-cuts).\n    """',
        '    """\n    Estimates output file size and download duration.\n\n'
        '    Args:\n'
        '    - clip_duration_sec: target clip (or full video) duration in seconds.\n'
        '    - total_duration_sec: source video total duration in seconds.\n'
        '    - quality_option: selected quality preset dict from analyze_youtube_url().\n'
        '    - avg_speed_mbps: saved average download speed in MB/s.\n'
        '    - accurate_cut: whether accurate re-encoding (--force-keyframes-at-cuts) is enabled.\n    """',
    ),
    ("# Способ 1: пропорция от известного размера потока", "# Method 1: proportional scaling from known stream size"),
    ("# Вычислим эффективный битрейт для отображения пользователю", "# Compute effective bitrate for display"),
    ("# Способ 2: расчет по битрейту потока (tbr / vbr + abr)", "# Method 2: stream bitrate estimation (tbr / vbr + abr)"),
    ("# Способ 3: эвристика по разрешению", "# Method 3: resolution heuristic fallback"),
    ("# В режиме MP3 перекодировка идет в постоянный битрейт 192 kbps", "# MP3 extraction encodes at constant 192 kbps"),
    ("# Пояснение точности для честного отображения в интерфейсе", "# Accuracy note displayed to the user"),
    ('note = "ориентир ±25%"', 'note = "est. ±25%"'),
    ("# Оценка времени скачивания по средней скорости пользователя (МБ/с)", "# Download time estimate based on saved average speed (MB/s)"),
    ("# В точном режиме FFmpeg дополнительно перекодирует видеокадры, это занимает время", "# Accurate mode adds FFmpeg video re-encoding overhead"),
    ("# Небольшой запас на рукопожатие yt-dlp/ffmpeg и сборку контейнера", "# Small overhead for yt-dlp/ffmpeg startup and container muxing"),
]

CHANNELS_PAIRS = [
    (
        '"""\nМодуль управления сохраненными YouTube-каналами и их просмотра (channels.json).\n'
        'Использует быстрый плоский режим yt-dlp (extract_flat=\'in_playlist\') без API-ключей Google:\n'
        '- Добавление канала по любой ссылке (@handle, /channel/UC..., /c/... или ссылке на видео канала);\n'
        '- Просмотр вкладок канала: Видео, Шортсы, Трансляции, Плейлисты (с пагинацией);\n'
        '- Просмотр видео внутри конкретного плейлиста;\n'
        '- Поиск любого видео по всему каналу через /search?query=...;\n'
        '- Кэширование ответов на 10 минут для мгновенного возврата назад в ленту.\n"""',
        '"""\nSaved YouTube channels and playlist browser manager (channels.json).\n'
        'Uses fast flat extraction in yt-dlp (extract_flat="in_playlist") without Google API keys:\n'
        '- Add channels via @handle, /channel/UC..., /c/..., or any video URL from that channel;\n'
        '- Browse Videos, Shorts, Live streams, and Playlists tabs with pagination;\n'
        '- Browse videos inside individual playlists;\n'
        '- Search any video across a channel via /search?query=...;\n'
        '- 10-minute in-memory TTL cache for instant back navigation.\n"""',
    ),
    ("CACHE_TTL_SEC = 600.0  # 10 минут", "CACHE_TTL_SEC = 600.0  # 10 minutes"),
    ('"""Приводит введенную строку (@name или URL) к валидному URL YouTube."""', '"""Normalizes a user-supplied channel handle or URL to a valid YouTube URL."""'),
    ('"Введите ссылку на YouTube-канал или @имя канала."', '"Enter a YouTube channel URL or @handle."'),
    ('"""Выбирает квадратный аватар канала из списка миниатюр yt-dlp."""', '"""Selects a square channel avatar from yt-dlp thumbnails."""'),
    ("# Предпочитаем размер ~88..250 px", "# Prefer avatar size around 88..250 px"),
    ("# Отсеиваем карточки каналов/плейлистов, если они попали в выдачу поиска", "# Filter out channel/playlist cards if returned in search results"),
    ('"""Потокобезопасное хранилище каналов (channels.json) + кэш запросов yt-dlp."""', '"""Thread-safe saved channels store (channels.json) with yt-dlp response cache."""'),
    ('"Канал не найден в сохраненном списке."', '"Channel not found in saved list."'),
    ('"""Распознает канал по ссылке (или по ссылке на его видео) и сохраняет в channels.json."""', '"""Resolves a channel from a channel or video URL and saves it to channels.json."""'),
    ("# Если вставили ссылку на конкретный ролик — сначала достаем URL его канала", "# If a video URL was provided, resolve its channel URL first"),
    ('"Не удалось определить канал для этого видео."', '"Could not determine the channel for this video."'),
    ('f"Не удалось получить канал из ссылки на видео: {exc}"', 'f"Failed to extract channel from video URL: {exc}"'),
    ("# Пробуем /videos (быстрый способ получить название, handle и аватар канала)", "# Probe /videos first to retrieve title, handle, and avatar quickly"),
    ('"Не удалось загрузить информацию о канале. Проверьте ссылку."', '"Failed to load channel info. Please check the URL."'),
    ("|Видео|Трансляции|Плейлисты", ""),
    ("# Не создаем дубликат, если канал уже сохранен", "# Avoid duplicate entries if channel is already saved"),
    ('"""Загружает порцию видео / шортсов / трансляций или плейлистов канала."""', '"""Fetches a page of channel videos, shorts, streams, or playlists."""'),
    ('f"Не удалось загрузить вкладку \'{safe_tab}\': {exc}"', 'f"Failed to load tab \'{safe_tab}\': {exc}"'),
    ('"""Ищет любое видео на конкретном канале по ключевому слову."""', '"""Searches for videos across a specific channel by keyword."""'),
    ('f"Ошибка поиска по каналу: {exc}"', 'f"Channel search error: {exc}"'),
    ('"""Загружает видео внутри выбранного плейлиста."""', '"""Fetches videos inside a selected playlist."""'),
    ('"Пустая ссылка на плейлист."', '"Playlist URL is empty."'),
    ('f"Не удалось открыть плейлист: {exc}"', 'f"Failed to open playlist: {exc}"'),
    ('"Плейлист"', '"Playlist"'),
]

DOWNLOADER_PAIRS = [
    (
        '"""\nЯдро работы с видео:\n'
        '- Анализ ссылки YouTube (yt-dlp extract_info без скачивания) и сбор списка качеств;\n'
        '- Автопоиск ffmpeg / ffprobe (настройки -> PATH -> встроенный static-ffmpeg);\n'
        '- Обновление yt-dlp прямо из интерфейса;\n'
        '- Сортировка загрузок по подпапкам Канал / Видео;\n'
        '- Параллельная очередь загрузок (ThreadPoolExecutor) + синхронизированная нарезка.\n"""',
        '"""\nCore media engine:\n'
        '- YouTube URL inspection via yt-dlp without downloading;\n'
        '- FFmpeg / FFprobe discovery (Settings -> PATH -> built-in static-ffmpeg);\n'
        '- In-app yt-dlp updater;\n'
        '- Optional subfolder sorting (Channel / Video);\n'
        '- Parallel ThreadPoolExecutor download queue + keyframe-synced fast cutting.\n"""',
    ),
    ('"""Возвращает путь к консольному python.exe (даже если программа запущена из pythonw.exe)."""', '"""Returns path to console python.exe (even when launched from pythonw.exe)."""'),
    ('"""Возвращает актуальную версию yt-dlp, установленную на диске."""', '"""Returns the currently installed yt-dlp version from disk."""'),
    ('"""Обновляет yt-dlp[default,deno] через pip без открытия консоли."""', '"""Updates yt-dlp[default,deno] via pip without popping up a console window."""'),
    ('"""Очищает имя файла/папки от запрещенных символов."""', '"""Sanitizes a file or folder name by removing invalid path characters."""'),
    ('"Таймкод не может быть отрицательным."', '"Timecode cannot be negative."'),
    ('"Пустой таймкод."', '"Timecode is empty."'),
    ('f"Некорректный формат времени \'{text}\'. Используйте MM:SS или HH:MM:SS."', 'f"Invalid time format \'{text}\'. Use MM:SS or HH:MM:SS."'),
    (
        '    """\n    Ищет ffmpeg и ffprobe:\n'
        '    1) В папке, указанной в настройках (напр. Shutter Encoder);\n'
        '    2) В системном PATH;\n'
        '    3) Через встроенный пакет static-ffmpeg (скачивается автоматически при отсутствии).\n    """',
        '    """\n    Resolves ffmpeg and ffprobe executables:\n'
        '    1) User-configured folder (e.g. Shutter Encoder);\n'
        '    2) System PATH;\n'
        '    3) Built-in static-ffmpeg package (auto-fetched if missing).\n    """',
    ),
    ('"Введите ссылку на видео YouTube."', '"Enter a YouTube video URL."'),
    ('f"Не удалось получить данные видео: {exc}"', 'f"Failed to fetch video info: {exc}"'),
    ('f"Ошибка анализа ссылки: {exc}"', 'f"URL analysis failed: {exc}"'),
    ('"YouTube не вернул информацию по этой ссылке."', '"YouTube returned no information for this URL."'),
    ('"360p (легкое)"', '"360p (light)"'),
    ('"Лучшее доступное (MP4)"', '"Best available (MP4)"'),
    ('"Только аудио (MP3 192 kbps)"', '"Audio only (MP3 192 kbps)"'),
    ('"Только аудио (M4A оригинал)"', '"Audio only (M4A original)"'),
    ('f"Не удалось получить прямой поток для предпросмотра: {exc}"', 'f"Failed to get direct preview stream: {exc}"'),
    ('"Для этого видео не найден прямой прогрессивный поток для браузера."', '"No browser-playable progressive stream found for this video."'),
    ('"Видео"', '"Video"'),
    ('"Отменено"', '"Cancelled"'),
    ('f"FFmpeg код {rc}"', 'f"FFmpeg exit code {rc}"'),
    ('f"Ошибка получения потоков: {exc}"', 'f"Failed to resolve streams: {exc}"'),
    ('f"Ошибка склейки FFmpeg (код {rc})"', 'f"FFmpeg muxing error (code {rc})"'),
    (
        '"FFmpeg не найден. Установите FFmpeg в PATH или укажите путь к папке с ffmpeg.exe в настройках."',
        '"FFmpeg not found. Install FFmpeg to PATH or set the ffmpeg.exe folder in Settings."',
    ),
    ('f"Процесс завершился с кодом {rc}."', 'f"Process exited with code {rc}."'),
    (
        '"YouTube временно ограничил запросы (HTTP 429). Уменьшите число потоков до 1–2."',
        '"YouTube temporarily rate-limited requests (HTTP 429). Reduce max threads to 1-2."',
    ),
]

APP_PAIRS = [
    ('"""\nYT Clip Studio — главный модуль веб-приложения на FastAPI.\n"""', '"""\nYT Clip Studio — main FastAPI web application server.\n"""'),
    ("# ---------------- Pydantic-схемы запросов ----------------", "# ---------------- Pydantic Request Schemas ----------------"),
    ("# ---------------- Маршруты API ----------------", "# ---------------- API Routes ----------------"),
    ("# ---------------- Маршруты каналов и плейлистов ----------------", "# ---------------- Channels & Playlists Routes ----------------"),
    ('f"Не удалось создать или открыть папку: {exc}"', 'f"Failed to create or open folder: {exc}"'),
    ('f"Не удалось обновить yt-dlp: {exc}"', 'f"Failed to update yt-dlp: {exc}"'),
    ('"Выберите папку для сохранения"', '"Select download folder"'),
    (
        'f"Системный диалог выбора папки недоступен ({exc}). Введите путь вручную."',
        'f"Native folder picker unavailable ({exc}). Enter path manually."',
    ),
    ('"Указанная папка не существует."', '"Specified folder does not exist."'),
    ('f"Не удалось открыть проводник: {exc}"', 'f"Failed to open file explorer: {exc}"'),
    ('"Список задач пуст."', '"Task list is empty."'),
    ('"Конечный таймкод фрагмента должен быть больше начального."', '"End timecode must be greater than start timecode."'),
    ('"Начальный таймкод выходит за пределы длительности видео."', '"Start timecode exceeds video duration."'),
    ('"Задачу невозможно отменить (уже завершена или не найдена)."', '"Task cannot be cancelled (already finished or not found)."'),
    ('"Нельзя удалить активную задачу — сначала отмените ее."', '"Cannot delete an active task — cancel it first."'),
    ('f"YT Clip Studio запущен: {url}"', 'f"YT Clip Studio running at: {url}"'),
]

DESKTOP_PAIRS = [
    (
        '"""\nЗапуск YT Clip Studio в виде полноценного настольного окна Windows (pywebview):\n'
        '- Подавляет всплывающие окна консоли для всех дочерних процессов (ffmpeg, ffprobe, deno, yt-dlp);\n'
        '- Отделяет окно от иконки Python на Панели задач (собственный AppUserModelID + WM_SETICON);\n'
        '- Корректно работает при запуске через pythonw.exe (без черного окна консоли);\n'
        '- При закрытии окна крестиком автоматически отменяет активные процессы и выключает сервер.\n"""',
        '"""\nNative Windows desktop launcher for YT Clip Studio (pywebview):\n'
        '- Suppresses console popups for all child processes (ffmpeg, ffprobe, deno, yt-dlp);\n'
        '- Separates taskbar identity from pythonw.exe (AppUserModelID + WM_SETICON);\n'
        '- Works cleanly under pythonw.exe without a console window;\n'
        '- Automatically cancels active downloads and shuts down the server on window close.\n"""',
    ),
    ("# Заглушка стандартных потоков при запуске через pythonw.exe", "# Redirect null std streams when launched via pythonw.exe"),
    ("# Запрещаем любым дочерним процессам (ffmpeg, ffprobe, deno, yt-dlp) открывать черные окна консоли", "# Prevent child processes (ffmpeg, ffprobe, deno, yt-dlp) from spawning console windows"),
    ('"""Отделяет приложение от общей группы pythonw.exe на Панели задач Windows."""', '"""Assigns a dedicated Windows AppUserModelID so the app is not grouped under pythonw.exe."""'),
    ('"""Устанавливает .ico иконку для заголовка окна, Alt+Tab и Панели задач."""', '"""Applies the .ico icon to the window titlebar, Alt+Tab, and Windows Taskbar."""'),
    ('"""Генерирует фирменную PNG-в-ICO иконку 64x64 с кнопкой Play без сторонних библиотек."""', '"""Generates a 64x64 PNG-in-ICO application icon with a Play symbol without extra dependencies."""'),
    ('"""Создает ярлык «YT Clip Studio» на Рабочем столе Windows."""', '"""Creates a \'YT Clip Studio\' shortcut on the Windows Desktop."""'),
    ('"YT Clip Studio — Ошибка запуска"', '"YT Clip Studio — Launch Error"'),
    ('f"Ярлык создан: {shortcut}"', 'f"Shortcut created: {shortcut}"'),
    ('"Сервер не ответил вовремя."', '"Server did not respond in time."'),
    ('f"Не удалось запустить локальный сервер FastAPI:\\n\\n{details}"', 'f"Failed to start local FastAPI server:\\n\\n{details}"'),
    (
        '"Не удалось загрузить модуль окна pywebview ({exc}).\\nЗапустите start.bat, чтобы доустановить зависимости."',
        '"Failed to load pywebview ({exc}).\\nRun start.bat to install missing dependencies."',
    ),
    ('f"Ошибка окна приложения:\\n\\n{traceback.format_exc()}"', 'f"Application window error:\\n\\n{traceback.format_exc()}"'),
    ('f"Критическая ошибка запуска:\\n\\n{traceback.format_exc()}"', 'f"Critical startup error:\\n\\n{traceback.format_exc()}"'),
]

START_BAT_NEW = """@echo off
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

if not exist ".venv\\Scripts\\python.exe" (
    echo [1/4] Creating virtual environment .venv...
    python -m venv .venv
    if errorlevel 1 (
        echo [Error] Failed to create .venv.
        pause
        exit /b 1
    )
)

call ".venv\\Scripts\\activate.bat"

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

start "" ".venv\\Scripts\\pythonw.exe" "%~dp0desktop.py"
exit /b 0

:install_err
echo [Error] Failed to install dependencies.
pause
exit /b 1
"""

INDEX_HTML_PAIRS = [
    ('<html lang="ru" data-theme="steel">', '<html lang="en" data-theme="steel">'),
    ("<!-- Верхняя шапка -->", "<!-- Top bar -->"),
    ("<!-- Полоса ссылки -->", "<!-- URL bar -->"),
    ("<!-- Полоса уведомлений -->", "<!-- Notification bar -->"),
    ("<!-- Основная рабочая область -->", "<!-- Main workspace -->"),
    ("<!-- ЛЕВАЯ ЧАСТЬ -->", "<!-- LEFT PANE -->"),
    ("<!-- ПРАВАЯ ЧАСТЬ -->", "<!-- RIGHT PANE -->"),
    ("<!-- Модальное окно настроек с вкладками -->", "<!-- Tabbed Settings Modal -->"),
    ("<!-- Вкладка 1: Основные настройки -->", "<!-- Tab 1: General Settings -->"),
    ("<!-- Вкладка 2: Управление сохраненными каналами -->", "<!-- Tab 2: Saved Channels -->"),
    ('data-i18n="loadBtn">Загрузить<', 'data-i18n="loadBtn">Load<'),
    ('data-i18n="pasteBtn">Вставить<', 'data-i18n="pasteBtn">Paste<'),
    ('data-i18n="channelsTitle">Сохраненные каналы<', 'data-i18n="channelsTitle">Saved channels<'),
    ('data-i18n="addBtn">Добавить<', 'data-i18n="addBtn">Add<'),
    ('data-i18n="backChannels">← Каналы<', 'data-i18n="backChannels">← Channels<'),
    ('data-i18n="tabVideos">Видео<', 'data-i18n="tabVideos">Videos<'),
    ('data-i18n="tabShorts">Шортсы<', 'data-i18n="tabShorts">Shorts<'),
    ('data-i18n="tabStreams">Трансляции<', 'data-i18n="tabStreams">Live<'),
    ('data-i18n="tabPlaylists">Плейлисты<', 'data-i18n="tabPlaylists">Playlists<'),
    ('title="Обновить"', 'title="Refresh"'),
    ('data-i18n="searchBtn">Найти<', 'data-i18n="searchBtn">Search<'),
    ('data-i18n="backPlaylists">← Плейлисты<', 'data-i18n="backPlaylists">← Playlists<'),
    ('data-i18n="backToBrowserBtn">← Каналы<', 'data-i18n="backToBrowserBtn">← Channels<'),
    ('data-i18n="hotkeys">Пробел · I · O · ←/→<', 'data-i18n="hotkeys">Space · I · O · ←/→<'),
    ('data-i18n="startLabel">Начало<', 'data-i18n="startLabel">Start<'),
    ('data-i18n="endLabel">Конец<', 'data-i18n="endLabel">End<'),
    ('data-i18n="fromPlayer">Из плеера<', 'data-i18n="fromPlayer">From player<'),
    ('data-i18n="fileNameLabel">Имя файла<', 'data-i18n="fileNameLabel">File name<'),
    ('data-i18n="qualityLabel">Качество / Формат<', 'data-i18n="qualityLabel">Quality / Format<'),
    ('data-i18n="fastMode">Быстрый режим<', 'data-i18n="fastMode">Fast mode<'),
    ('data-i18n="accurateMode">Точный (до секунды)<', 'data-i18n="accurateMode">Accurate (frame-exact)<'),
    ('data-i18n="addClip">\n            + Добавить фрагмент\n', 'data-i18n="addClip">\n            + Add clip\n'),
    ('data-i18n="downloadFull">Скачать полное видео<', 'data-i18n="downloadFull">Download full video<'),
    ('data-i18n="clipsTitle">Фрагменты<', 'data-i18n="clipsTitle">Clips<'),
    ('data-i18n="selectAll">Выбрать все<', 'data-i18n="selectAll">Select all<'),
    ('data-i18n="downloadAll">Скачать все<', 'data-i18n="downloadAll">Download all<'),
    ('data-i18n="queueTitle">Очередь загрузок<', 'data-i18n="queueTitle">Download queue<'),
    ('data-i18n="clearFinished">Очистить завершенные<', 'data-i18n="clearFinished">Clear finished<'),
    ('data-i18n="settingsTitle">Настройки<', 'data-i18n="settingsTitle">Settings<'),
    ('data-i18n="tabGeneral">Основные<', 'data-i18n="tabGeneral">General<'),
    ('data-i18n="tabChannels">Каналы<', 'data-i18n="tabChannels">Channels<'),
    ('data-i18n="saveFolder">Папка сохранения<', 'data-i18n="saveFolder">Save folder<'),
    ('data-i18n="browse">Обзор<', 'data-i18n="browse">Browse<'),
    ('data-i18n="appFolderBtn">В папку программы<', 'data-i18n="appFolderBtn">App folder<'),
    ('data-i18n="open">Открыть<', 'data-i18n="open">Open<'),
    ('data-i18n="organizeFoldersLabel">Сортировать по папкам: Канал / Видео / Фрагменты<', 'data-i18n="organizeFoldersLabel">Organize into folders: Channel / Video / Clips<'),
    ('data-i18n="ffmpegFolder">Папка с ffmpeg.exe (опционально, иначе берется встроенный)<', 'data-i18n="ffmpegFolder">ffmpeg.exe folder (optional, built-in used otherwise)<'),
    ('data-i18n="threadsLabel">Потоки скачивания<', 'data-i18n="threadsLabel">Download threads<'),
    ('data-i18n="avgSpeedLabel">Средняя скорость (прогноз)<', 'data-i18n="avgSpeedLabel">Average speed (estimate)<'),
    ('data-i18n="languageLabel">Язык интерфейса<', 'data-i18n="languageLabel">Interface language<'),
    ('data-i18n="themeLabel">Палитра оформления<', 'data-i18n="themeLabel">Color theme<'),
    ('data-i18n="themeSteel">Холодная сталь<', 'data-i18n="themeSteel">Cold Steel<'),
    ('data-i18n="themeWarm">Тёплый графит<', 'data-i18n="themeWarm">Warm Umber<'),
    ('data-i18n="themeLight">Светлая тема<', 'data-i18n="themeLight">Light Theme<'),
    ('data-i18n="ytdlpCoreLabel">Ядро загрузчика (yt-dlp)<', 'data-i18n="ytdlpCoreLabel">Downloader core (yt-dlp)<'),
    ('data-i18n="updateYtdlpBtn">Обновить yt-dlp<', 'data-i18n="updateYtdlpBtn">Update yt-dlp<'),
    ('data-i18n="addChannelLabel">Добавить канал (@имя, ссылка на канал или на любое его видео)<', 'data-i18n="addChannelLabel">Add channel (@handle, channel link, or any video link)<'),
    ('data-i18n="cancel">Отмена<', 'data-i18n="cancel">Cancel<'),
    ('data-i18n="save">Сохранить<', 'data-i18n="save">Save<'),
]

STYLES_CSS_PAIRS = [
    ("/* Палитра 1: Холодная сталь (по умолчанию) */", "/* Theme 1: Cold Steel (default) */"),
    ("/* Палитра 2: Тёплый графит */", "/* Theme 2: Warm Umber */"),
    ("/* Палитра 3: Светлая тема */", "/* Theme 3: Light */"),
    ("/* 1. Верхняя шапка */", "/* 1. Top bar */"),
    ("/* Кнопки */", "/* Buttons */"),
    ("/* 2. Полоса ссылки */", "/* 2. URL bar */"),
    ("/* 3. Двухколоночная рабочая зона */", "/* 3. Two-column workspace */"),
    ("/* Левая колонка */", "/* Left pane */"),
    ("/* Браузер каналов и плейлистов внутри области предпросмотра */", "/* Channel and playlist browser inside preview area */"),
    ("/* Сетка сохраненных каналов */", "/* Saved channels grid */"),
    ("/* Список видео и плейлистов внутри канала */", "/* Channel videos and playlists list */"),
    ("/* Полоса под плеером */", "/* Telemetry strip under player */"),
    ("/* Конструктор фрагмента */", "/* Clip builder */"),
    ("/* Правая колонка */", "/* Right pane */"),
    ("/* Строки списка */", "/* List rows */"),
    ("/* Прогресс-бар */", "/* Progress bar */"),
    ("/* Модальное окно настроек с вкладками */", "/* Tabbed settings modal */"),
    ("/* Вкладки и форма */", "/* Tabs & form */"),
    ("/* Прокрутка */", "/* Scrollbar */"),
]

APP_JS_TAIL_PAIRS = [
    ('  lang: "ru",', '  lang: "en",'),
    ("const tr = () => I18N[state.lang] || I18N.ru;", "const tr = () => I18N[state.lang] || I18N.en;"),
    ('const valid = ["ru", "en", "pl"].includes(lang) ? lang : "ru";', 'const valid = ["ru", "en", "pl"].includes(lang) ? lang : "en";'),
    ("// ---------------- Утилиты времени и форматирования ----------------", "// ---------------- Time & formatting utilities ----------------"),
    ("// ---------------- Каналы и плейлисты ----------------", "// ---------------- Channels & playlists ----------------"),
    ("// ---------------- Настройки, модалка, обновление yt-dlp ----------------", "// ---------------- Settings, modal, yt-dlp updater ----------------"),
    ('$("languageSelect").value = data.config.language || "ru";', '$("languageSelect").value = data.config.language || "en";'),
    ('applyLanguage(data.config.language || "ru");', 'applyLanguage(data.config.language || "en");'),
    ('applyLanguage(state.settings.language || "ru");', 'applyLanguage(state.settings.language || "en");'),
    ("// ---------------- Плеер предпросмотра ----------------", "// ---------------- Preview player ----------------"),
    ("// ---------------- Анализ видео и прогноз ----------------", "// ---------------- Video analysis & estimation ----------------"),
    ("// ---------------- Менеджер фрагментов ----------------", "// ---------------- Clip manager ----------------"),
    ("// ---------------- Очередь загрузок и WebSocket ----------------", "// ---------------- Download queue & WebSocket ----------------"),
    ("/**\n * Клиентская логика YT Clip Studio.\n */", "/**\n * Client-side logic for YT Clip Studio.\n */"),
]


def main() -> None:
    targets: list[tuple[Path, list[tuple[str, str]], bool]] = [
        (BASE_DIR / "config_store.py", CONFIG_STORE_PAIRS, True),
        (BASE_DIR / "estimator.py", ESTIMATOR_PAIRS, True),
        (BASE_DIR / "channels.py", CHANNELS_PAIRS, True),
        (BASE_DIR / "downloader.py", DOWNLOADER_PAIRS, True),
        (BASE_DIR / "app.py", APP_PAIRS, True),
        (BASE_DIR / "desktop.py", DESKTOP_PAIRS, True),
        (BASE_DIR / "static" / "index.html", INDEX_HTML_PAIRS, False),
        (BASE_DIR / "static" / "styles.css", STYLES_CSS_PAIRS, False),
    ]

    for path, pairs, is_py in targets:
        if not path.exists():
            print(f"[SKIP] Missing: {path.name}")
            continue
        original = path.read_text(encoding="utf-8")
        updated = apply_replacements(original, pairs)
        if is_py:
            compile(updated, str(path), "exec")
        path.write_text(updated, encoding="utf-8")
        rem = len(CYRILLIC_RE.findall(updated))
        print(f"[OK] {path.relative_to(BASE_DIR)} (remaining Cyrillic chars: {rem})")

    # Update start.bat
    bat_path = BASE_DIR / "start.bat"
    if bat_path.exists():
        bat_path.write_text(START_BAT_NEW, encoding="utf-8")
        print("[OK] start.bat")

    # Update static/app.js carefully without touching I18N.ru / I18N.pl
    js_path = BASE_DIR / "static" / "app.js"
    if js_path.exists():
        js_text = js_path.read_text(encoding="utf-8")
        marker = "\nconst state = {"
        idx = js_text.find(marker)
        if idx == -1:
            raise RuntimeError("Could not locate 'const state = {' in static/app.js")
        head = apply_replacements(js_text[:idx], [APP_JS_TAIL_PAIRS[-1]])
        tail = apply_replacements(js_text[idx:], APP_JS_TAIL_PAIRS[:-1])
        new_js = head + tail
        js_path.write_text(new_js, encoding="utf-8")
        rem_tail = len(CYRILLIC_RE.findall(tail))
        print(f"[OK] static/app.js (I18N intact, remaining Cyrillic chars in code: {rem_tail})")

    print("\nDone! You can now delete localize_repo.py and commit changes in GitHub Desktop.")


if __name__ == "__main__":
    main()