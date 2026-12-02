# YT Clip Studio

A lightweight desktop application for video editors built with **Python (FastAPI + pywebview)** and vanilla **HTML/CSS/JavaScript**. Designed for browsing YouTube channels, previewing videos, and downloading full videos or timecode-trimmed clips without opening a browser.

## Features

- **Native Windows Desktop App (`pywebview`):** Runs in its own window with no console popups, cleanly shuts down the local server on exit, and creates a desktop shortcut with a custom icon.
- **Channel & Playlist Browser (`yt-dlp`, no API key required):**
  - Save your favorite YouTube channels (using `@handle`, channel URL, or any video URL from that channel).
  - Browse **Videos**, **Shorts**, **Live**, and **Playlists** tabs with paginated loading.
  - Search any video across an entire channel or open and filter videos inside a specific playlist.
- **Built-in Preview Player:** YouTube IFrame Player API with automatic Direct Stream HTML5 `<video>` fallback (when embedding is disabled by the uploader) and auto-pause at the end of a selected clip.
- **Two Cutting Modes:**
  - **Fast Mode (no video re-encoding):** Starts at the nearest keyframe with exact audio/video synchronization (`-copyts` + `ffprobe` + `-itsoffset`).
  - **Accurate Mode (frame-exact):** Re-encodes via FFmpeg (`--force-keyframes-at-cuts`) for exact second-level cuts.
- **Size & Time Estimation + Live Queue:** Estimates file size from stream `filesize`/bitrate (`VBR`) and download time before starting; runs parallel downloads via `ThreadPoolExecutor` (1–4 threads) with real-time progress, speed, and ETA over **WebSocket**.
- **Auto Folder Organization:** Automatically sorts downloads into `downloads / Channel / Video / Clip.mp4` (can be toggled in settings).
- **Customization:** 3 color themes (**Cold Steel**, **Warm Umber**, **Light Theme**), 3 interface languages (**English**, **Russian**, **Polish**), and one-click `yt-dlp` updates from Settings.

## Player Hotkeys

- `Space` — Play / Pause
- `I` — Set clip Start from current player position
- `O` — Set clip End from current player position
- `←` / `→` — Seek ±5 sec (`Shift + ←/→` for ±1 sec)

## Quick Start (Windows)

1. Clone the repository or download and extract the `.zip` archive.
2. Run **`start.bat`**.
3. The launcher script will automatically:
   - verify Python 3.10+ (or install it via `winget` if missing);
   - create a `.venv` virtual environment and install dependencies (`FastAPI`, `Uvicorn`, `yt-dlp`, `Deno`, `pywebview`);
   - fetch `ffmpeg.exe` and `ffprobe.exe` via `static-ffmpeg` if FFmpeg is not already in `PATH` (or you can point to an existing FFmpeg folder, such as Shutter Encoder, in Settings);
   - create a **YT Clip Studio** desktop shortcut and launch the app.

## Project Structure

- `desktop.py` — Desktop window launcher (`pywebview`), `.ico` and shortcut generator, subprocess console suppression.
- `app.py` — FastAPI server, REST API endpoints, and WebSocket progress hub.
- `channels.py` — Channel subscriptions (`channels.json`), channel/playlist fetching, and channel search with caching.
- `downloader.py` — `yt-dlp` format inspection, `ThreadPoolExecutor` download queue, and keyframe-synced `ffmpeg`/`ffprobe` cutting.
- `estimator.py` — File size and download time estimation.
- `config_store.py` — Thread-safe user settings storage (`config.json`).
- `static/` — Frontend UI (`index.html`, `styles.css`, `app.js`).

## Disclaimer

This project is intended for personal editing workflows and educational use. It relies on open-source tools (`yt-dlp` and `FFmpeg`); users are responsible for complying with copyright laws and platform Terms of Service.