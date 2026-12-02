"""
YT Clip Studio — главный модуль веб-приложения на FastAPI.
"""

from __future__ import annotations

import asyncio
import os
import subprocess
import sys
import threading
import webbrowser
from contextlib import asynccontextmanager
from pathlib import Path
from typing import Any

import uvicorn
from fastapi import FastAPI, HTTPException, WebSocket, WebSocketDisconnect
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field

from channels import ChannelManager
from config_store import ConfigStore, get_default_download_dir
from downloader import (
    DownloadManager,
    analyze_youtube_url,
    get_direct_stream_url,
    get_ytdlp_version,
    parse_timecode,
    resolve_ffmpeg_binaries,
    update_ytdlp_package,
)
from estimator import estimate_media_download

BASE_DIR = Path(__file__).resolve().parent
STATIC_DIR = BASE_DIR / "static"

config_store = ConfigStore()
channel_manager = ChannelManager()
main_loop: asyncio.AbstractEventLoop | None = None


class WebSocketHub:
    def __init__(self) -> None:
        self._connections: set[WebSocket] = set()
        self._lock = threading.Lock()

    async def connect(self, ws: WebSocket) -> None:
        await ws.accept()
        with self._lock:
            self._connections.add(ws)

    def disconnect(self, ws: WebSocket) -> None:
        with self._lock:
            self._connections.discard(ws)

    async def broadcast(self, payload: dict[str, Any]) -> None:
        with self._lock:
            targets = list(self._connections)
        if not targets:
            return
        dead: list[WebSocket] = []
        for ws in targets:
            try:
                await ws.send_json(payload)
            except Exception:
                dead.append(ws)
        if dead:
            with self._lock:
                for ws in dead:
                    self._connections.discard(ws)


ws_hub = WebSocketHub()


def _on_queue_update(snapshot: dict[str, Any]) -> None:
    if main_loop and main_loop.is_running():
        asyncio.run_coroutine_threadsafe(ws_hub.broadcast(snapshot), main_loop)


download_manager = DownloadManager(config_store=config_store, on_update=_on_queue_update)


@asynccontextmanager
async def lifespan(_app: FastAPI):
    global main_loop
    main_loop = asyncio.get_running_loop()
    yield


app = FastAPI(title="YT Clip Studio", version="1.0.0", lifespan=lifespan)
app.mount("/static", StaticFiles(directory=str(STATIC_DIR)), name="static")


# ---------------- Pydantic-схемы запросов ----------------

class AnalyzeRequest(BaseModel):
    url: str


class ChannelAddRequest(BaseModel):
    url: str


class EstimateRequest(BaseModel):
    clip_duration_sec: float
    total_duration_sec: float
    quality_option: dict[str, Any]
    accurate_cut: bool = False


class EnqueueItem(BaseModel):
    url: str
    video_title: str
    channel_name: str = ""
    mode: str = Field(default="clip", pattern="^(clip|full)$")
    start_sec: float | str = 0.0
    end_sec: float | str = 0.0
    total_duration: float = 0.0
    quality_option: dict[str, Any]
    accurate_cut: bool = False
    filename: str = ""


class EnqueueRequest(BaseModel):
    items: list[EnqueueItem]


class SettingsUpdateRequest(BaseModel):
    download_dir: str | None = None
    ffmpeg_dir: str | None = None
    max_workers: int | None = None
    last_avg_speed_mbps: float | None = None
    language: str | None = None
    theme: str | None = None
    organize_by_folders: bool | None = None


class OpenFolderRequest(BaseModel):
    file_path: str | None = None
    folder_path: str | None = None


# ---------------- Маршруты API ----------------

@app.get("/")
def serve_index() -> FileResponse:
    return FileResponse(str(STATIC_DIR / "index.html"))


@app.get("/api/settings")
def get_settings() -> dict[str, Any]:
    cfg = config_store.get_all()
    ffmpeg_status = resolve_ffmpeg_binaries(cfg.get("ffmpeg_dir", ""))
    return {
        "config": cfg,
        "ffmpeg": ffmpeg_status,
        "default_download_dir": get_default_download_dir(),
        "ytdlp_version": get_ytdlp_version(),
    }


@app.post("/api/settings")
def update_settings(req: SettingsUpdateRequest) -> dict[str, Any]:
    try:
        updated = config_store.update(
            download_dir=req.download_dir,
            ffmpeg_dir=req.ffmpeg_dir,
            max_workers=req.max_workers,
            last_avg_speed_mbps=req.last_avg_speed_mbps,
            language=req.language,
            theme=req.theme,
            organize_by_folders=req.organize_by_folders,
        )
    except OSError as exc:
        raise HTTPException(status_code=400, detail=f"Не удалось создать или открыть папку: {exc}") from exc

    if req.max_workers is not None:
        download_manager.reconfigure_workers(updated["max_workers"])

    ffmpeg_status = resolve_ffmpeg_binaries(updated.get("ffmpeg_dir", ""))
    if ffmpeg_status["available"]:
        download_manager.clear_ffmpeg_errors()
    return {
        "config": updated,
        "ffmpeg": ffmpeg_status,
        "default_download_dir": get_default_download_dir(),
        "ytdlp_version": get_ytdlp_version(),
    }


@app.post("/api/update-ytdlp")
def api_update_ytdlp() -> dict[str, Any]:
    try:
        return update_ytdlp_package()
    except Exception as exc:
        raise HTTPException(status_code=500, detail=f"Не удалось обновить yt-dlp: {exc}") from exc


# ---------------- Маршруты каналов и плейлистов ----------------

@app.get("/api/channels")
def list_channels() -> dict[str, Any]:
    return {"channels": channel_manager.list_channels()}


@app.post("/api/channels")
def add_channel(req: ChannelAddRequest) -> dict[str, Any]:
    try:
        ch = channel_manager.add_channel(req.url)
        return {"channel": ch, "channels": channel_manager.list_channels()}
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc


@app.delete("/api/channels/{channel_id}")
def delete_channel(channel_id: str) -> dict[str, Any]:
    channels = channel_manager.remove_channel(channel_id)
    return {"channels": channels}


@app.get("/api/channels/{channel_id}/items")
def get_channel_items(
    channel_id: str,
    tab: str = "videos",
    start: int = 1,
    count: int = 30,
    refresh: bool = False,
) -> dict[str, Any]:
    try:
        return channel_manager.fetch_channel_items(
            channel_id=channel_id,
            tab=tab,
            start=start,
            count=count,
            refresh=refresh,
        )
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc


@app.get("/api/channels/{channel_id}/search")
def search_channel(
    channel_id: str,
    q: str = "",
    start: int = 1,
    count: int = 30,
    refresh: bool = False,
) -> dict[str, Any]:
    try:
        return channel_manager.search_channel_videos(
            channel_id=channel_id,
            query=q,
            start=start,
            count=count,
            refresh=refresh,
        )
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc


@app.get("/api/playlist/items")
def get_playlist_items(
    url: str,
    start: int = 1,
    count: int = 30,
    refresh: bool = False,
) -> dict[str, Any]:
    try:
        return channel_manager.fetch_playlist_videos(
            playlist_url=url,
            start=start,
            count=count,
            refresh=refresh,
        )
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc


@app.post("/api/browse-folder")
def browse_folder() -> dict[str, str]:
    def _ask() -> str:
        import tkinter as tk
        from tkinter import filedialog

        root = tk.Tk()
        root.withdraw()
        root.attributes("-topmost", True)
        current_dir = config_store.get_all().get("download_dir", "")
        selected = filedialog.askdirectory(initialdir=current_dir or None, title="Выберите папку для сохранения")
        root.destroy()
        return selected or ""

    try:
        chosen = _ask()
    except Exception as exc:
        raise HTTPException(
            status_code=500,
            detail=f"Системный диалог выбора папки недоступен ({exc}). Введите путь вручную.",
        ) from exc

    if chosen:
        config_store.update(download_dir=chosen)
    return {"path": chosen}


@app.post("/api/open-folder")
def open_folder(req: OpenFolderRequest) -> dict[str, bool]:
    target_file = Path(req.file_path) if req.file_path else None
    target_dir = Path(req.folder_path) if req.folder_path else (target_file.parent if target_file else None)

    if not target_dir or not target_dir.exists():
        raise HTTPException(status_code=404, detail="Указанная папка не существует.")

    try:
        if os.name == "nt":
            if target_file and target_file.exists():
                subprocess.Popen(["explorer", "/select,", os.path.normpath(str(target_file))])
            else:
                os.startfile(str(target_dir))  # type: ignore[attr-defined]
        elif sys.platform == "darwin":
            if target_file and target_file.exists():
                subprocess.Popen(["open", "-R", str(target_file)])
            else:
                subprocess.Popen(["open", str(target_dir)])
        else:
            subprocess.Popen(["xdg-open", str(target_dir)])
    except Exception as exc:
        raise HTTPException(status_code=500, detail=f"Не удалось открыть проводник: {exc}") from exc

    return {"ok": True}


@app.post("/api/analyze")
def analyze_video(req: AnalyzeRequest) -> dict[str, Any]:
    cfg = config_store.get_all()
    try:
        return analyze_youtube_url(req.url, ffmpeg_dir=cfg.get("ffmpeg_dir", ""))
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc


@app.post("/api/direct-stream")
def direct_stream(req: AnalyzeRequest) -> dict[str, str]:
    try:
        return get_direct_stream_url(req.url)
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc


@app.post("/api/estimate")
def estimate_download(req: EstimateRequest) -> dict[str, Any]:
    cfg = config_store.get_all()
    return estimate_media_download(
        clip_duration_sec=req.clip_duration_sec,
        total_duration_sec=req.total_duration_sec,
        quality_option=req.quality_option,
        avg_speed_mbps=cfg.get("last_avg_speed_mbps", 8.0),
        accurate_cut=req.accurate_cut,
    )


@app.get("/api/queue")
def get_queue() -> dict[str, Any]:
    return download_manager.get_snapshot()


@app.post("/api/queue/enqueue")
def enqueue(req: EnqueueRequest) -> dict[str, Any]:
    if not req.items:
        raise HTTPException(status_code=400, detail="Список задач пуст.")

    prepared: list[dict[str, Any]] = []
    for item in req.items:
        data = item.model_dump()
        if data["mode"] == "clip":
            try:
                start_s = parse_timecode(data["start_sec"])
                end_s = parse_timecode(data["end_sec"])
            except ValueError as exc:
                raise HTTPException(status_code=400, detail=str(exc)) from exc

            if end_s <= start_s:
                raise HTTPException(
                    status_code=400,
                    detail="Конечный таймкод фрагмента должен быть больше начального.",
                )
            if data["total_duration"] > 0 and start_s >= data["total_duration"]:
                raise HTTPException(
                    status_code=400,
                    detail="Начальный таймкод выходит за пределы длительности видео.",
                )
            data["start_sec"] = start_s
            data["end_sec"] = end_s
        else:
            data["start_sec"] = 0.0
            data["end_sec"] = float(data["total_duration"])

        prepared.append(data)

    created = download_manager.enqueue_tasks(prepared)
    return {"created": created, "snapshot": download_manager.get_snapshot()}


@app.post("/api/queue/cancel/{task_id}")
def cancel_task(task_id: str) -> dict[str, Any]:
    ok = download_manager.cancel_task(task_id)
    if not ok:
        raise HTTPException(status_code=400, detail="Задачу невозможно отменить (уже завершена или не найдена).")
    return {"ok": True}


@app.delete("/api/queue/{task_id}")
def delete_task(task_id: str) -> dict[str, Any]:
    ok = download_manager.remove_task(task_id)
    if not ok:
        raise HTTPException(status_code=400, detail="Нельзя удалить активную задачу — сначала отмените ее.")
    return {"ok": True}


@app.post("/api/queue/clear")
def clear_finished() -> dict[str, int]:
    removed = download_manager.clear_finished()
    return {"removed": removed}


@app.websocket("/ws/progress")
async def websocket_progress(ws: WebSocket) -> None:
    await ws_hub.connect(ws)
    try:
        await ws.send_json(download_manager.get_snapshot())
        while True:
            await ws.receive_text()
    except WebSocketDisconnect:
        ws_hub.disconnect(ws)
    except Exception:
        ws_hub.disconnect(ws)


if __name__ == "__main__":
    host = "127.0.0.1"
    port = 8000
    url = f"http://{host}:{port}"

    threading.Timer(1.0, lambda: webbrowser.open(url)).start()
    print(f"YT Clip Studio запущен: {url}")
    uvicorn.run(app, host=host, port=port, log_level="warning")