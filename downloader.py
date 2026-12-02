"""
Ядро работы с видео:
- Анализ ссылки YouTube (yt-dlp extract_info без скачивания) и сбор списка качеств;
- Автопоиск ffmpeg / ffprobe (настройки -> PATH -> встроенный static-ffmpeg);
- Обновление yt-dlp прямо из интерфейса;
- Сортировка загрузок по подпапкам Канал / Видео;
- Параллельная очередь загрузок (ThreadPoolExecutor) + синхронизированная нарезка.
"""

from __future__ import annotations

import codecs
import os
import re
import shutil
import signal
import subprocess
import sys
import threading
import time
import uuid
from concurrent.futures import ThreadPoolExecutor
from dataclasses import asdict, dataclass, field
from pathlib import Path
from typing import Any, Callable

import yt_dlp

from config_store import ConfigStore
from estimator import estimate_media_download


FFMPEG_TIME_RE = re.compile(r"time=(\d+):(\d+):(\d+(?:\.\d+)?)")
FFMPEG_SIZE_RE = re.compile(r"size=\s*(\d+)\s*(KiB|kB|MiB|MB|B)", re.IGNORECASE)
FFMPEG_SPEED_RE = re.compile(r"speed=\s*([\d.]+)x")
INVALID_FILENAME_RE = re.compile(r'[<>:"/\\|?*\x00-\x1f]')

NO_WINDOW_FLAG = subprocess.CREATE_NO_WINDOW if os.name == "nt" else 0


def _get_cli_python() -> str:
    """Возвращает путь к консольному python.exe (даже если программа запущена из pythonw.exe)."""
    exe = Path(sys.executable)
    if os.name == "nt" and exe.name.lower() == "pythonw.exe":
        py = exe.with_name("python.exe")
        if py.exists():
            return str(py)
    return str(exe)


def get_ytdlp_version() -> str:
    """Возвращает актуальную версию yt-dlp, установленную на диске."""
    try:
        res = subprocess.run(
            [_get_cli_python(), "-c", "import yt_dlp; print(yt_dlp.version.__version__)"],
            capture_output=True,
            stdin=subprocess.DEVNULL,
            text=True,
            creationflags=NO_WINDOW_FLAG,
            timeout=10,
            check=False,
        )
        ver = res.stdout.strip()
        if ver:
            return ver
    except Exception:
        pass
    return getattr(getattr(yt_dlp, "version", None), "__version__", "unknown")


def update_ytdlp_package() -> dict[str, Any]:
    """Обновляет yt-dlp[default,deno] через pip без открытия консоли."""
    old_ver = get_ytdlp_version()
    res = subprocess.run(
        [_get_cli_python(), "-m", "pip", "install", "-U", "yt-dlp[default,deno]"],
        capture_output=True,
        stdin=subprocess.DEVNULL,
        text=True,
        encoding="utf-8",
        errors="replace",
        creationflags=NO_WINDOW_FLAG,
        timeout=180,
        check=False,
    )
    if res.returncode != 0:
        err = (res.stderr or res.stdout or "pip error").strip()
        raise RuntimeError(err[-400:])

    new_ver = get_ytdlp_version()
    return {
        "ok": True,
        "old_version": old_ver,
        "new_version": new_ver,
        "updated": old_ver != new_ver,
    }


def sanitize_filename(name: str, fallback: str = "youtube_clip", max_len: int = 110) -> str:
    """Очищает имя файла/папки от запрещенных символов."""
    cleaned = INVALID_FILENAME_RE.sub("_", name or "").strip(" .")
    cleaned = re.sub(r"\s+", " ", cleaned)
    if not cleaned:
        return fallback
    return cleaned[:max_len].strip(" .") or fallback


def parse_timecode(value: str | float | int) -> float:
    if isinstance(value, (int, float)):
        if value < 0:
            raise ValueError("Таймкод не может быть отрицательным.")
        return float(value)

    text = str(value).strip()
    if not text:
        raise ValueError("Пустой таймкод.")

    parts = text.split(":")
    try:
        if len(parts) == 1:
            sec = float(parts[0].replace(",", "."))
        elif len(parts) == 2:
            mins = int(parts[0])
            sec = mins * 60 + float(parts[1].replace(",", "."))
        elif len(parts) == 3:
            hours = int(parts[0])
            mins = int(parts[1])
            sec = hours * 3600 + mins * 60 + float(parts[2].replace(",", "."))
        else:
            raise ValueError
    except ValueError as exc:
        raise ValueError(f"Некорректный формат времени '{text}'. Используйте MM:SS или HH:MM:SS.") from exc

    if sec < 0:
        raise ValueError("Таймкод не может быть отрицательным.")
    return sec


def format_timecode(seconds: float) -> str:
    total = max(0, int(round(seconds)))
    h = total // 3600
    m = (total % 3600) // 60
    s = total % 60
    return f"{h:02d}:{m:02d}:{s:02d}"


def resolve_ffmpeg_binaries(ffmpeg_dir: str = "") -> dict[str, Any]:
    """
    Ищет ffmpeg и ffprobe:
    1) В папке, указанной в настройках (напр. Shutter Encoder);
    2) В системном PATH;
    3) Через встроенный пакет static-ffmpeg (скачивается автоматически при отсутствии).
    """
    ffmpeg_exe = None
    ffprobe_exe = None

    if ffmpeg_dir:
        candidate_path = Path(ffmpeg_dir.strip().strip('"'))
        search_dir = candidate_path.parent if candidate_path.is_file() else candidate_path
        if search_dir.exists() and search_dir.is_dir():
            for name in ("ffmpeg.exe", "ffmpeg"):
                p = search_dir / name
                if p.is_file():
                    ffmpeg_exe = str(p)
                    break
            for name in ("ffprobe.exe", "ffprobe"):
                p = search_dir / name
                if p.is_file():
                    ffprobe_exe = str(p)
                    break

    if not ffmpeg_exe:
        ffmpeg_exe = shutil.which("ffmpeg")
    if not ffprobe_exe:
        ffprobe_exe = shutil.which("ffprobe")

    if not ffmpeg_exe or not ffprobe_exe:
        try:
            import static_ffmpeg  # type: ignore[import-not-found]
            static_ffmpeg.add_paths(weak=True)
            if not ffmpeg_exe:
                ffmpeg_exe = shutil.which("ffmpeg")
            if not ffprobe_exe:
                ffprobe_exe = shutil.which("ffprobe")
        except Exception:
            pass

    return {
        "available": bool(ffmpeg_exe),
        "ffmpeg_path": ffmpeg_exe or "",
        "ffprobe_path": ffprobe_exe or "",
        "location_arg": str(Path(ffmpeg_exe).parent) if ffmpeg_exe else "",
    }


def _select_best_audio_format(formats: list[dict[str, Any]]) -> dict[str, Any] | None:
    audio_only = [
        f for f in formats
        if f.get("vcodec") == "none" and f.get("acodec") not in (None, "none")
    ]
    if not audio_only:
        return None
    return max(
        audio_only,
        key=lambda f: (
            1 if f.get("ext") == "m4a" else 0,
            float(f.get("abr") or f.get("tbr") or 0),
        ),
    )


def _pick_video_format(
    formats: list[dict[str, Any]],
    max_height: int,
    min_fps: int | None = None,
    max_fps: int | None = None,
) -> dict[str, Any] | None:
    candidates = []
    for f in formats:
        if f.get("vcodec") in (None, "none"):
            continue
        h = f.get("height")
        if not h or h > max_height:
            continue
        fps = float(f.get("fps") or 30)
        if min_fps is not None and fps < min_fps:
            continue
        if max_fps is not None and fps > max_fps:
            continue
        candidates.append(f)

    if not candidates:
        return None

    return max(
        candidates,
        key=lambda f: (
            int(f.get("height") or 0),
            float(f.get("fps") or 0),
            float(f.get("vbr") or f.get("tbr") or 0),
        ),
    )


def analyze_youtube_url(url: str, ffmpeg_dir: str = "") -> dict[str, Any]:
    clean_url = url.strip()
    if not clean_url:
        raise ValueError("Введите ссылку на видео YouTube.")

    ffmpeg_info = resolve_ffmpeg_binaries(ffmpeg_dir)
    ydl_opts: dict[str, Any] = {
        "quiet": True,
        "no_warnings": True,
        "noplaylist": True,
        "skip_download": True,
    }
    if ffmpeg_info["location_arg"]:
        ydl_opts["ffmpeg_location"] = ffmpeg_info["location_arg"]

    try:
        with yt_dlp.YoutubeDL(ydl_opts) as ydl:
            info = ydl.extract_info(clean_url, download=False)
    except yt_dlp.utils.DownloadError as exc:
        raise ValueError(f"Не удалось получить данные видео: {exc}") from exc
    except Exception as exc:
        raise ValueError(f"Ошибка анализа ссылки: {exc}") from exc

    if not info:
        raise ValueError("YouTube не вернул информацию по этой ссылке.")

    if "entries" in info and info["entries"]:
        info = info["entries"][0]

    formats: list[dict[str, Any]] = info.get("formats") or []
    duration = float(info.get("duration") or 0)
    best_audio = _select_best_audio_format(formats)
    audio_bytes = float((best_audio or {}).get("filesize") or (best_audio or {}).get("filesize_approx") or 0)
    audio_kbps = float((best_audio or {}).get("abr") or (best_audio or {}).get("tbr") or 128)

    video_heights = [int(f["height"]) for f in formats if f.get("vcodec") != "none" and f.get("height")]
    max_avail_height = max(video_heights) if video_heights else 0

    presets_spec = [
        ("2160p", "4K (2160p)", 2160, None, None),
        ("1440p", "2K (1440p)", 1440, None, None),
        ("1080p60", "1080p 60fps", 1080, 45, None),
        ("1080p", "1080p Full HD", 1080, None, 35),
        ("720p", "720p HD", 720, None, None),
        ("480p", "480p SD", 480, None, None),
        ("360p", "360p (легкое)", 360, None, None),
    ]

    quality_options: list[dict[str, Any]] = []
    seen_ids: set[str] = set()

    for q_id, q_label, target_h, min_fps, max_fps in presets_spec:
        if target_h > 360 and max_avail_height < target_h * 0.9:
            continue

        v_fmt = _pick_video_format(formats, target_h, min_fps=min_fps, max_fps=max_fps)
        if q_id == "1080p60" and not v_fmt:
            continue
        if q_id == "1080p" and not v_fmt:
            v_fmt = _pick_video_format(formats, 1080)
            if v_fmt and "1080p60" in seen_ids:
                continue

        if not v_fmt and max_avail_height > 0:
            continue

        v_bytes = float((v_fmt or {}).get("filesize") or (v_fmt or {}).get("filesize_approx") or 0)
        v_kbps = float((v_fmt or {}).get("vbr") or (v_fmt or {}).get("tbr") or 0)
        has_audio_embedded = bool(v_fmt and v_fmt.get("acodec") not in (None, "none"))

        total_bytes = v_bytes + (0 if has_audio_embedded else audio_bytes)
        total_kbps = v_kbps + (0 if has_audio_embedded else audio_kbps)

        seen_ids.add(q_id)
        quality_options.append(
            {
                "id": q_id,
                "label": q_label,
                "height": int((v_fmt or {}).get("height") or target_h),
                "fps": int(round(float((v_fmt or {}).get("fps") or 30))),
                "total_bytes": total_bytes if (v_bytes > 0) else 0,
                "total_kbps": round(total_kbps, 1) if v_kbps > 0 else 0,
                "is_audio": False,
            }
        )

    if not quality_options:
        quality_options.append(
            {
                "id": "1080p",
                "label": "Лучшее доступное (MP4)",
                "height": max_avail_height or 1080,
                "fps": 30,
                "total_bytes": 0,
                "total_kbps": 0,
                "is_audio": False,
            }
        )

    quality_options.append(
        {
            "id": "audio_mp3",
            "label": "Только аудио (MP3 192 kbps)",
            "height": 0,
            "fps": 0,
            "total_bytes": 0,
            "total_kbps": 192.0,
            "is_audio": True,
        }
    )
    quality_options.append(
        {
            "id": "audio_m4a",
            "label": "Только аудио (M4A оригинал)",
            "height": 0,
            "fps": 0,
            "total_bytes": audio_bytes,
            "total_kbps": round(audio_kbps, 1),
            "is_audio": True,
        }
    )

    return {
        "video_id": info.get("id", ""),
        "webpage_url": info.get("webpage_url") or clean_url,
        "title": info.get("title") or "YouTube Video",
        "uploader": info.get("channel") or info.get("uploader") or "YouTube",
        "duration": duration,
        "duration_str": format_timecode(duration),
        "thumbnail": info.get("thumbnail") or "",
        "is_live": bool(info.get("is_live", False)),
        "quality_options": quality_options,
    }


def get_direct_stream_url(url: str) -> dict[str, str]:
    ydl_opts: dict[str, Any] = {
        "quiet": True,
        "no_warnings": True,
        "noplaylist": True,
        "skip_download": True,
        "format": "best[ext=mp4][acodec!=none][vcodec!=none]/best[acodec!=none][vcodec!=none]",
    }
    try:
        with yt_dlp.YoutubeDL(ydl_opts) as ydl:
            info = ydl.extract_info(url.strip(), download=False)
    except Exception as exc:
        raise ValueError(f"Не удалось получить прямой поток для предпросмотра: {exc}") from exc

    stream_url = info.get("url")
    if not stream_url:
        raise ValueError("Для этого видео не найден прямой прогрессивный поток для браузера.")

    return {
        "stream_url": stream_url,
        "ext": info.get("ext", "mp4"),
        "resolution": f"{info.get('height', '?')}p",
    }


def _build_format_selector_str(quality_id: str) -> str:
    if quality_id == "audio_mp3":
        return "bestaudio/best"
    if quality_id == "audio_m4a":
        return "bestaudio[ext=m4a]/bestaudio/best"

    selectors = {
        "2160p": "bv*[height<=2160]+ba[ext=m4a]/bv*[height<=2160]+ba/b[height<=2160]",
        "1440p": "bv*[height<=1440]+ba[ext=m4a]/bv*[height<=1440]+ba/b[height<=1440]",
        "1080p60": "bv*[height<=1080][fps>35]+ba[ext=m4a]/bv*[height<=1080][fps>35]+ba/bv*[height<=1080]+ba/b[height<=1080]",
        "1080p": "bv*[height<=1080][fps<=35]+ba[ext=m4a]/bv*[height<=1080][fps<=35]+ba/bv*[height<=1080]+ba/b[height<=1080]",
        "720p": "bv*[height<=720]+ba[ext=m4a]/bv*[height<=720]+ba/b[height<=720]",
        "480p": "bv*[height<=480]+ba[ext=m4a]/bv*[height<=480]+ba/b[height<=480]",
        "360p": "bv*[height<=360]+ba[ext=m4a]/bv*[height<=360]+ba/b[height<=360]",
    }
    return selectors.get(quality_id, "bv*+ba[ext=m4a]/bv*+ba/b")


def _build_format_cli_args(quality_id: str) -> list[str]:
    fmt = _build_format_selector_str(quality_id)
    if quality_id == "audio_mp3":
        return ["-f", fmt, "-x", "--audio-format", "mp3", "--audio-quality", "192K"]
    if quality_id == "audio_m4a":
        return ["-f", fmt, "-x", "--audio-format", "m4a"]
    return ["-f", fmt, "--merge-output-format", "mp4"]


def _reserve_unique_stem(output_dir: Path, desired_name: str, expected_ext: str) -> tuple[Path, str]:
    output_dir.mkdir(parents=True, exist_ok=True)
    clean_stem = sanitize_filename(desired_name, max_len=90)
    candidate_stem = clean_stem
    counter = 1
    while (output_dir / f"{candidate_stem}.{expected_ext}").exists():
        candidate_stem = f"{clean_stem} ({counter})"
        counter += 1
    final_path = output_dir / f"{candidate_stem}.{expected_ext}"
    return final_path, str(output_dir / candidate_stem)


def _format_ffmpeg_headers(headers: dict[str, Any] | None) -> list[str]:
    if not headers:
        return []
    lines = "".join(f"{k}: {v}\r\n" for k, v in headers.items() if v is not None)
    if not lines:
        return []
    return ["-headers", lines]


def _probe_first_pts(ffprobe_exe: str, file_path: Path, stream_spec: str) -> float | None:
    if not ffprobe_exe or not file_path.exists():
        return None
    try:
        res = subprocess.run(
            [
                ffprobe_exe,
                "-v", "error",
                "-select_streams", stream_spec,
                "-show_entries", "packet=pts_time",
                "-read_intervals", "%+#12",
                "-of", "csv=p=0",
                str(file_path),
            ],
            capture_output=True,
            stdin=subprocess.DEVNULL,
            text=True,
            encoding="utf-8",
            errors="replace",
            creationflags=NO_WINDOW_FLAG,
            check=False,
        )
        pts_values: list[float] = []
        for raw_line in res.stdout.splitlines():
            val = raw_line.strip().rstrip(",")
            if not val or val == "N/A":
                continue
            try:
                pts_values.append(float(val))
            except ValueError:
                pass
        if pts_values:
            return min(pts_values)

        res2 = subprocess.run(
            [
                ffprobe_exe,
                "-v", "error",
                "-select_streams", stream_spec,
                "-show_entries", "stream=start_time",
                "-of", "csv=p=0",
                str(file_path),
            ],
            capture_output=True,
            stdin=subprocess.DEVNULL,
            text=True,
            encoding="utf-8",
            errors="replace",
            creationflags=NO_WINDOW_FLAG,
            check=False,
        )
        for raw_line in res2.stdout.splitlines():
            val = raw_line.strip().rstrip(",")
            if val and val != "N/A":
                return float(val)
    except Exception:
        pass
    return None


@dataclass
class DownloadTask:
    id: str
    url: str
    video_title: str
    mode: str
    start_sec: float
    end_sec: float
    start_str: str
    end_str: str
    quality_id: str
    quality_label: str
    accurate_cut: bool
    filename: str
    output_dir: str
    output_path: str
    total_bytes_est: int
    estimated_time_sec: int

    status: str = "queued"
    progress: float = 0.0
    speed_mbps: float = 0.0
    downloaded_bytes: int = 0
    eta_sec: int | None = None
    error_message: str = ""
    created_at: float = field(default_factory=time.time)

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


class DownloadManager:
    def __init__(
        self,
        config_store: ConfigStore,
        on_update: Callable[[dict[str, Any]], None] | None = None,
    ) -> None:
        self._config_store = config_store
        self._on_update = on_update
        self._lock = threading.Lock()

        max_workers = self._config_store.get_all()["max_workers"]
        self._executor = ThreadPoolExecutor(max_workers=max_workers, thread_name_prefix="ytclip")
        self._current_max_workers = max_workers

        self._tasks: dict[str, DownloadTask] = {}
        self._task_order: list[str] = []
        self._processes: dict[str, subprocess.Popen[bytes]] = {}
        self._cancelled_ids: set[str] = set()
        self._last_emit_ts: float = 0.0

    def reconfigure_workers(self, new_max_workers: int) -> None:
        clamped = max(1, min(4, int(new_max_workers)))
        with self._lock:
            if clamped == self._current_max_workers:
                return
            self._current_max_workers = clamped
            old_executor = self._executor
            self._executor = ThreadPoolExecutor(max_workers=clamped, thread_name_prefix="ytclip")
            old_executor.shutdown(wait=False)

    def clear_ffmpeg_errors(self) -> int:
        removed = 0
        with self._lock:
            to_delete = [
                tid for tid, t in self._tasks.items()
                if t.status == "error" and "FFmpeg" in t.error_message
            ]
            for tid in to_delete:
                self._tasks.pop(tid, None)
                if tid in self._task_order:
                    self._task_order.remove(tid)
                removed += 1
        if removed:
            self._emit_state(force=True)
        return removed

    def enqueue_tasks(self, items: list[dict[str, Any]]) -> list[dict[str, Any]]:
        cfg = self._config_store.get_all()
        base_dir = Path(cfg["download_dir"])
        organize = bool(cfg.get("organize_by_folders", True))
        avg_speed = float(cfg["last_avg_speed_mbps"])
        created: list[DownloadTask] = []

        for item in items:
            mode = item.get("mode", "clip")
            quality_option = item["quality_option"]
            quality_id = quality_option["id"]
            expected_ext = "mp3" if quality_id == "audio_mp3" else ("m4a" if quality_id == "audio_m4a" else "mp4")

            start_sec = float(item.get("start_sec", 0.0))
            end_sec = float(item.get("end_sec", 0.0))
            total_duration = float(item.get("total_duration", 0.0))
            clip_dur = total_duration if mode == "full" else max(0.5, end_sec - start_sec)
            accurate_cut = bool(item.get("accurate_cut", False))

            est = estimate_media_download(
                clip_duration_sec=clip_dur,
                total_duration_sec=total_duration,
                quality_option=quality_option,
                avg_speed_mbps=avg_speed,
                accurate_cut=accurate_cut and mode == "clip",
            )

            video_title = item.get("video_title") or "Video"
            channel_name = item.get("channel_name") or "YouTube"
            if organize:
                target_dir = (
                    base_dir
                    / sanitize_filename(channel_name, "YouTube", max_len=55)
                    / sanitize_filename(video_title, "Video", max_len=65)
                )
            else:
                target_dir = base_dir

            desired_name = item.get("filename") or (
                f"{format_timecode(start_sec).replace(':', '-')}_{format_timecode(end_sec).replace(':', '-')}"
                if mode == "clip"
                else video_title
            )
            final_path, _ = _reserve_unique_stem(target_dir, desired_name, expected_ext)

            with self._lock:
                stale_ids = [
                    tid for tid, old in self._tasks.items()
                    if old.status in ("error", "cancelled")
                    and (
                        (
                            old.url == item["url"]
                            and old.mode == mode
                            and abs(old.start_sec - start_sec) < 0.5
                            and abs(old.end_sec - end_sec) < 0.5
                        )
                        or old.output_path == str(final_path)
                    )
                ]
                for tid in stale_ids:
                    self._tasks.pop(tid, None)
                    if tid in self._task_order:
                        self._task_order.remove(tid)

            task = DownloadTask(
                id=uuid.uuid4().hex[:10],
                url=item["url"],
                video_title=video_title,
                mode=mode,
                start_sec=start_sec,
                end_sec=end_sec,
                start_str=format_timecode(start_sec),
                end_str=format_timecode(end_sec),
                quality_id=quality_id,
                quality_label=quality_option.get("label", quality_id),
                accurate_cut=accurate_cut and mode == "clip",
                filename=final_path.name,
                output_dir=str(target_dir),
                output_path=str(final_path),
                total_bytes_est=est["estimated_bytes"],
                estimated_time_sec=est["estimated_time_sec"],
                eta_sec=est["estimated_time_sec"],
            )

            with self._lock:
                self._tasks[task.id] = task
                self._task_order.append(task.id)
            created.append(task)
            self._executor.submit(self._run_task, task.id)

        self._emit_state(force=True)
        return [t.to_dict() for t in created]

    def cancel_task(self, task_id: str) -> bool:
        with self._lock:
            task = self._tasks.get(task_id)
            if not task or task.status in ("completed", "cancelled", "error"):
                return False

            self._cancelled_ids.add(task_id)
            proc = self._processes.get(task_id)
            task.status = "cancelled"
            task.speed_mbps = 0.0
            task.eta_sec = None

        if proc and proc.poll() is None:
            self._kill_process_tree(proc)

        self._emit_state(force=True)
        return True

    def remove_task(self, task_id: str) -> bool:
        with self._lock:
            task = self._tasks.get(task_id)
            if not task or task.status in ("queued", "downloading", "processing"):
                return False
            self._tasks.pop(task_id, None)
            if task_id in self._task_order:
                self._task_order.remove(task_id)
        self._emit_state(force=True)
        return True

    def clear_finished(self) -> int:
        removed = 0
        with self._lock:
            to_delete = [
                tid for tid, t in self._tasks.items()
                if t.status in ("completed", "cancelled", "error")
            ]
            for tid in to_delete:
                self._tasks.pop(tid, None)
                if tid in self._task_order:
                    self._task_order.remove(tid)
                removed += 1
        self._emit_state(force=True)
        return removed

    def get_snapshot(self) -> dict[str, Any]:
        with self._lock:
            tasks_list = [self._tasks[tid].to_dict() for tid in self._task_order if tid in self._tasks]
            active_tasks = [t for t in self._tasks.values() if t.status in ("queued", "downloading", "processing")]
            running_count = sum(1 for t in self._tasks.values() if t.status in ("downloading", "processing"))

            total_est = sum(max(t.total_bytes_est, t.downloaded_bytes) for t in active_tasks)
            total_dl = sum(t.downloaded_bytes for t in active_tasks)
            total_speed = sum(t.speed_mbps for t in active_tasks if t.status in ("downloading", "processing"))

            overall_progress = (
                round(sum(t.progress for t in active_tasks) / len(active_tasks), 1)
                if active_tasks
                else (100.0 if tasks_list else 0.0)
            )

            remaining_bytes = max(0, total_est - total_dl)
            if total_speed > 0.05 and remaining_bytes > 0:
                overall_eta = int(round((remaining_bytes / (1024 * 1024)) / total_speed))
            else:
                etas = [t.eta_sec for t in active_tasks if t.eta_sec is not None]
                overall_eta = max(etas) if etas else None

            return {
                "tasks": tasks_list,
                "summary": {
                    "active_count": len(active_tasks),
                    "running_count": running_count,
                    "max_workers": self._current_max_workers,
                    "overall_progress": overall_progress,
                    "total_speed_mbps": round(total_speed, 2),
                    "total_downloaded_bytes": total_dl,
                    "total_estimated_bytes": total_est,
                    "overall_eta_sec": overall_eta,
                },
            }

    def _emit_state(self, force: bool = False) -> None:
        if not self._on_update:
            return
        now = time.monotonic()
        if not force and (now - self._last_emit_ts) < 0.2:
            return
        self._last_emit_ts = now
        self._on_update(self.get_snapshot())

    def _kill_process_tree(self, proc: subprocess.Popen[bytes]) -> None:
        try:
            if os.name == "nt":
                subprocess.run(
                    ["taskkill", "/F", "/T", "/PID", str(proc.pid)],
                    stdout=subprocess.DEVNULL,
                    stderr=subprocess.DEVNULL,
                    stdin=subprocess.DEVNULL,
                    creationflags=NO_WINDOW_FLAG,
                    check=False,
                )
            else:
                os.killpg(os.getpgid(proc.pid), signal.SIGTERM)
        except Exception:
            try:
                proc.kill()
            except Exception:
                pass

    def _cleanup_partial_files(self, output_path: str, task_id: str) -> None:
        target = Path(output_path)
        parent = target.parent
        stem = target.stem
        if not parent.exists():
            return
        for item in parent.iterdir():
            if item.name.startswith(f".tmp_{task_id}_") or (
                item.name.startswith(stem)
                and (item.name.endswith(".part") or item.name.endswith(".ytdl") or ".part-" in item.name)
            ):
                try:
                    item.unlink(missing_ok=True)
                except OSError:
                    pass

    def _spawn_and_stream(
        self,
        task_id: str,
        cmd: list[str],
        on_line: Callable[[str], None],
    ) -> tuple[int, list[str]]:
        popen_kwargs: dict[str, Any] = {
            "stdin": subprocess.DEVNULL,
            "stdout": subprocess.PIPE,
            "stderr": subprocess.STDOUT,
            "bufsize": 0,
        }
        if os.name == "nt":
            popen_kwargs["creationflags"] = subprocess.CREATE_NEW_PROCESS_GROUP | subprocess.CREATE_NO_WINDOW
        else:
            popen_kwargs["start_new_session"] = True

        proc = subprocess.Popen(cmd, **popen_kwargs)
        with self._lock:
            self._processes[task_id] = proc
            if task_id in self._cancelled_ids:
                self._kill_process_tree(proc)

        assert proc.stdout is not None
        fd = proc.stdout.fileno()
        decoder = codecs.getincrementaldecoder("utf-8")(errors="replace")
        buf = ""
        tail_lines: list[str] = []

        while True:
            raw = os.read(fd, 4096)
            if not raw:
                break
            buf += decoder.decode(raw)
            while True:
                idx_n = buf.find("\n")
                idx_r = buf.find("\r")
                if idx_n == -1 and idx_r == -1:
                    break
                if idx_n == -1:
                    split_at = idx_r
                elif idx_r == -1:
                    split_at = idx_n
                else:
                    split_at = min(idx_n, idx_r)

                line_part = buf[:split_at].strip()
                buf = buf[split_at + 1:]
                if line_part:
                    tail_lines.append(line_part)
                    if len(tail_lines) > 15:
                        tail_lines.pop(0)
                    on_line(line_part)

        rem = (buf + decoder.decode(b"", final=True)).strip()
        if rem:
            tail_lines.append(rem)
            on_line(rem)

        rc = proc.wait()
        with self._lock:
            self._processes.pop(task_id, None)
        return rc, tail_lines

    def _run_ffmpeg_segment(
        self,
        task: DownloadTask,
        cmd: list[str],
        pts_start: float,
        pts_end: float,
        pct_from: float,
        pct_to: float,
        base_bytes: int,
        measured_speeds: list[float],
    ) -> tuple[bool, int, str]:
        effective_origin: float | None = None
        last_bytes = 0
        last_ts = time.monotonic()
        start_wall = last_ts

        def on_line(line: str) -> None:
            nonlocal effective_origin, last_bytes, last_ts
            time_m = FFMPEG_TIME_RE.search(line)
            if not time_m:
                return

            hh, mm, ss = int(time_m.group(1)), int(time_m.group(2)), float(time_m.group(3))
            cur_pts = hh * 3600 + mm * 60 + ss
            if effective_origin is None:
                effective_origin = min(pts_start, cur_pts)

            span = max(0.5, pts_end - effective_origin)
            frac = min(1.0, max(0.0, (cur_pts - effective_origin) / span))
            pct = pct_from + frac * (pct_to - pct_from)

            size_m = FFMPEG_SIZE_RE.search(line)
            now_ts = time.monotonic()
            seg_bytes = last_bytes
            if size_m:
                val = int(size_m.group(1))
                unit = size_m.group(2).lower()
                mult = 1024 * 1024 if unit in ("mb", "mib") else (1024 if unit in ("kb", "kib") else 1)
                seg_bytes = val * mult

            spd_m = FFMPEG_SPEED_RE.search(line)
            speed_x = float(spd_m.group(1)) if spd_m else 0.0

            with self._lock:
                if task.id in self._cancelled_ids:
                    return
                task.progress = round(pct, 1)
                task.downloaded_bytes = base_bytes + seg_bytes
                if seg_bytes >= last_bytes:
                    dt = now_ts - last_ts
                    if dt >= 0.35:
                        inst_mbps = ((seg_bytes - last_bytes) / (1024 * 1024)) / dt
                        if inst_mbps > 0.02:
                            task.speed_mbps = round(
                                task.speed_mbps * 0.5 + inst_mbps * 0.5 if task.speed_mbps > 0 else inst_mbps,
                                2,
                            )
                            measured_speeds.append(task.speed_mbps)
                        last_bytes = seg_bytes
                        last_ts = now_ts

                if speed_x > 0.05 and pct_to > pct_from:
                    rem_clip = max(0.0, pts_end - cur_pts)
                    task.eta_sec = max(0, int(round(rem_clip / speed_x)))
                elif frac > 0.03:
                    wall_elapsed = now_ts - start_wall
                    task.eta_sec = max(0, int(round(wall_elapsed * (1.0 - frac) / frac)))
            self._emit_state()

        rc, tail = self._spawn_and_stream(task.id, cmd, on_line)
        if task.id in self._cancelled_ids:
            return False, last_bytes, "Отменено"
        if rc != 0:
            err = next((l for l in reversed(tail) if "error" in l.lower() or "http" in l.lower()), tail[-1] if tail else f"FFmpeg код {rc}")
            return False, last_bytes, err
        return True, max(last_bytes, task.downloaded_bytes - base_bytes), ""

    def _run_synced_fast_clip(
        self,
        task: DownloadTask,
        ffmpeg_info: dict[str, Any],
        measured_speeds: list[float],
    ) -> tuple[bool, bool, str]:
        ffmpeg_exe = ffmpeg_info["ffmpeg_path"]
        ffprobe_exe = ffmpeg_info["ffprobe_path"]
        if not ffprobe_exe:
            return False, True, ""

        fmt_str = _build_format_selector_str(task.quality_id)
        ydl_opts: dict[str, Any] = {
            "quiet": True,
            "no_warnings": True,
            "noplaylist": True,
            "skip_download": True,
            "format": fmt_str,
            "ffmpeg_location": ffmpeg_info["location_arg"],
        }
        try:
            with yt_dlp.YoutubeDL(ydl_opts) as ydl:
                info = ydl.extract_info(task.url, download=False)
        except Exception as exc:
            return False, False, f"Ошибка получения потоков: {exc}"

        req_fmts = info.get("requested_formats") or []
        if len(req_fmts) != 2:
            return False, True, ""

        v_fmt, a_fmt = req_fmts[0], req_fmts[1]
        if v_fmt.get("vcodec") in (None, "none"):
            v_fmt, a_fmt = a_fmt, v_fmt

        if v_fmt.get("protocol") not in ("http", "https") or a_fmt.get("protocol") not in ("http", "https"):
            return False, True, ""

        out_path = Path(task.output_path)
        temp_v = out_path.parent / f".tmp_{task.id}_v.mkv"
        temp_a = out_path.parent / f".tmp_{task.id}_a.mka"

        try:
            cmd_v = [
                ffmpeg_exe, "-y",
                *_format_ffmpeg_headers(v_fmt.get("http_headers")),
                "-ss", f"{task.start_sec:.3f}",
                "-to", f"{task.end_sec:.3f}",
                "-i", v_fmt["url"],
                "-copyts", "-c:v", "copy", "-an",
                "-f", "matroska", str(temp_v),
            ]
            ok, v_bytes, err = self._run_ffmpeg_segment(
                task, cmd_v, task.start_sec, task.end_sec, 0.0, 72.0, 0, measured_speeds
            )
            if not ok:
                return False, False, err

            first_v_pts = _probe_first_pts(ffprobe_exe, temp_v, "v:0")
            if first_v_pts is None:
                first_v_pts = task.start_sec

            cmd_a = [
                ffmpeg_exe, "-y",
                *_format_ffmpeg_headers(a_fmt.get("http_headers")),
                "-ss", f"{max(0.0, first_v_pts):.3f}",
                "-to", f"{task.end_sec + 0.25:.3f}",
                "-i", a_fmt["url"],
                "-copyts", "-c:a", "copy", "-vn",
                "-f", "matroska", str(temp_a),
            ]
            ok, a_bytes, err = self._run_ffmpeg_segment(
                task, cmd_a, first_v_pts, task.end_sec, 72.0, 95.0, v_bytes, measured_speeds
            )
            if not ok:
                return False, False, err

            with self._lock:
                if task.id in self._cancelled_ids:
                    return False, False, "Отменено"
                task.status = "processing"
                task.progress = 96.0
                task.speed_mbps = 0.0
                task.eta_sec = 2
            self._emit_state(force=True)

            first_a_pts = _probe_first_pts(ffprobe_exe, temp_a, "a:0")
            audio_offset = (first_a_pts - first_v_pts) if first_a_pts is not None else 0.0
            if abs(audio_offset) > 30.0:
                audio_offset = 0.0

            acodec = str(a_fmt.get("acodec") or "").lower()
            audio_is_aac = acodec.startswith("mp4a") or a_fmt.get("ext") == "m4a"

            cmd_merge = [
                ffmpeg_exe, "-y",
                "-i", str(temp_v),
                "-itsoffset", f"{audio_offset:.6f}",
                "-i", str(temp_a),
                "-map", "0:v:0",
                "-map", "1:a:0",
                "-c:v", "copy",
                *(["-c:a", "copy"] if audio_is_aac else ["-c:a", "aac", "-b:a", "192k"]),
                "-shortest",
                "-avoid_negative_ts", "make_zero",
                "-movflags", "+faststart",
                str(out_path),
            ]
            rc, tail = self._spawn_and_stream(task.id, cmd_merge, lambda _: None)
            if task.id in self._cancelled_ids:
                return False, False, "Отменено"
            if rc != 0:
                err_txt = tail[-1] if tail else f"Ошибка склейки FFmpeg (код {rc})"
                return False, False, err_txt

            return True, False, ""
        finally:
            temp_v.unlink(missing_ok=True)
            temp_a.unlink(missing_ok=True)

    def _run_task(self, task_id: str) -> None:
        with self._lock:
            task = self._tasks.get(task_id)
            if not task or task_id in self._cancelled_ids:
                return
            task.status = "downloading"
            task.progress = 0.0

        self._emit_state(force=True)

        cfg = self._config_store.get_all()
        ffmpeg_info = resolve_ffmpeg_binaries(cfg.get("ffmpeg_dir", ""))

        if not ffmpeg_info["available"]:
            with self._lock:
                task.status = "error"
                task.error_message = (
                    "FFmpeg не найден. Установите FFmpeg в PATH или укажите путь к папке с ffmpeg.exe в настройках."
                )
            self._emit_state(force=True)
            return

        out_path = Path(task.output_path)
        measured_speeds: list[float] = []
        start_wall_ts = time.monotonic()

        try:
            is_audio_only = task.quality_id in ("audio_mp3", "audio_m4a")
            use_ytdlp_fallback = True

            if task.mode == "clip" and not task.accurate_cut and not is_audio_only:
                ok, need_fallback, err_msg = self._run_synced_fast_clip(task, ffmpeg_info, measured_speeds)
                if ok:
                    use_ytdlp_fallback = False
                elif not need_fallback:
                    if task_id in self._cancelled_ids:
                        self._cleanup_partial_files(task.output_path, task_id)
                        return
                    raise RuntimeError(err_msg)

            if use_ytdlp_fallback:
                out_stem = str(out_path.with_suffix(""))
                cmd: list[str] = [
                    _get_cli_python(),
                    "-m",
                    "yt_dlp",
                    "--no-playlist",
                    "--newline",
                    "--no-colors",
                    "--encoding",
                    "utf-8",
                    "--ffmpeg-location",
                    ffmpeg_info["location_arg"],
                    "--progress-template",
                    (
                        "download:YT_PROG|%(progress.status)s|%(progress.downloaded_bytes)s|"
                        "%(progress.total_bytes)s|%(progress.total_bytes_estimate)s|"
                        "%(progress.speed)s|%(progress.eta)s"
                    ),
                ]
                cmd.extend(_build_format_cli_args(task.quality_id))

                if task.mode == "clip":
                    cmd.extend(["--download-sections", f"*{task.start_sec:.3f}-{task.end_sec:.3f}"])
                    if task.accurate_cut:
                        cmd.append("--force-keyframes-at-cuts")

                cmd.extend(["-o", f"{out_stem}.%(ext)s", task.url])

                last_ff_bytes = 0
                last_ff_ts = time.monotonic()
                recent_errors: list[str] = []

                def on_ytdlp_line(stripped: str) -> None:
                    nonlocal last_ff_bytes, last_ff_ts
                    if stripped.startswith("YT_PROG|"):
                        parts = stripped.split("|")
                        if len(parts) >= 7:
                            p_status = parts[1]
                            dl_raw, tot_raw, est_raw, spd_raw, eta_raw = parts[2:7]

                            def to_float(s: str) -> float | None:
                                if not s or s in ("NA", "None", "unknown"):
                                    return None
                                try:
                                    return float(s)
                                except ValueError:
                                    return None

                            dl_bytes = to_float(dl_raw)
                            tot_bytes = to_float(tot_raw) or to_float(est_raw)
                            spd_bps = to_float(spd_raw)
                            eta_s = to_float(eta_raw)

                            with self._lock:
                                if task_id in self._cancelled_ids:
                                    return
                                if p_status == "finished":
                                    task.status = "processing"
                                    task.speed_mbps = 0.0
                                    task.eta_sec = None
                                else:
                                    task.status = "downloading"
                                    if dl_bytes is not None:
                                        task.downloaded_bytes = int(dl_bytes)
                                    if tot_bytes and tot_bytes > 0:
                                        task.total_bytes_est = int(tot_bytes)
                                        task.progress = round(min(99.5, (task.downloaded_bytes / tot_bytes) * 100.0), 1)
                                    if spd_bps is not None and spd_bps > 0:
                                        mbps = spd_bps / (1024 * 1024)
                                        task.speed_mbps = round(mbps, 2)
                                        measured_speeds.append(mbps)
                                    if eta_s is not None:
                                        task.eta_sec = max(0, int(round(eta_s)))
                            self._emit_state()
                        return

                    time_m = FFMPEG_TIME_RE.search(stripped)
                    if time_m and task.mode == "clip":
                        hh, mm, ss = int(time_m.group(1)), int(time_m.group(2)), float(time_m.group(3))
                        clip_elapsed = hh * 3600 + mm * 60 + ss
                        clip_total = max(0.5, task.end_sec - task.start_sec)
                        pct = min(99.0, max(0.0, (clip_elapsed / clip_total) * 100.0))

                        size_m = FFMPEG_SIZE_RE.search(stripped)
                        now_ts = time.monotonic()
                        new_bytes: int | None = None
                        if size_m:
                            val = int(size_m.group(1))
                            unit = size_m.group(2).lower()
                            mult = 1024 * 1024 if unit in ("mb", "mib") else (1024 if unit in ("kb", "kib") else 1)
                            new_bytes = val * mult

                        spd_m = FFMPEG_SPEED_RE.search(stripped)
                        speed_x = float(spd_m.group(1)) if spd_m else 0.0

                        with self._lock:
                            if task_id in self._cancelled_ids:
                                return
                            task.status = "processing" if task.accurate_cut and pct > 5 else "downloading"
                            task.progress = round(pct, 1)
                            if new_bytes is not None and new_bytes >= last_ff_bytes:
                                dt = now_ts - last_ff_ts
                                if dt >= 0.35:
                                    inst_mbps = ((new_bytes - last_ff_bytes) / (1024 * 1024)) / dt
                                    if inst_mbps > 0.02:
                                        task.speed_mbps = round(
                                            task.speed_mbps * 0.5 + inst_mbps * 0.5 if task.speed_mbps > 0 else inst_mbps,
                                            2,
                                        )
                                        measured_speeds.append(task.speed_mbps)
                                    last_ff_bytes = new_bytes
                                    last_ff_ts = now_ts
                                task.downloaded_bytes = new_bytes

                            if speed_x > 0.05:
                                task.eta_sec = max(0, int(round((clip_total - clip_elapsed) / speed_x)))
                            elif pct > 2.0:
                                wall_elapsed = now_ts - start_wall_ts
                                task.eta_sec = max(0, int(round(wall_elapsed * (100.0 - pct) / pct)))
                        self._emit_state()
                        return

                    if any(tag in stripped for tag in ("[Merger]", "[ExtractAudio]", "[VideoRemuxer]", "[Fixup")):
                        with self._lock:
                            if task_id not in self._cancelled_ids:
                                task.status = "processing"
                                task.progress = max(task.progress, 96.0)
                                task.eta_sec = 2
                        self._emit_state(force=True)
                        return

                    if "ERROR:" in stripped or "HTTP Error 429" in stripped:
                        recent_errors.append(stripped)

                rc, _ = self._spawn_and_stream(task_id, cmd, on_ytdlp_line)
                if task_id in self._cancelled_ids:
                    self._cleanup_partial_files(task.output_path, task_id)
                    return
                if rc != 0:
                    err_text = recent_errors[-1] if recent_errors else f"Процесс завершился с кодом {rc}."
                    if "429" in err_text:
                        err_text = "YouTube временно ограничил запросы (HTTP 429). Уменьшите число потоков до 1–2."
                    raise RuntimeError(err_text)

            actual_size = out_path.stat().st_size if out_path.exists() else task.downloaded_bytes
            wall_total = max(0.5, time.monotonic() - start_wall_ts)
            avg_measured = (
                sum(measured_speeds) / len(measured_speeds)
                if measured_speeds
                else (actual_size / (1024 * 1024)) / wall_total
            )
            if avg_measured > 0.15 and not task.accurate_cut:
                self._config_store.record_measured_speed(avg_measured)

            with self._lock:
                task.status = "completed"
                task.progress = 100.0
                task.speed_mbps = 0.0
                task.eta_sec = 0
                if actual_size > 0:
                    task.downloaded_bytes = actual_size
                    task.total_bytes_est = actual_size

        except Exception as exc:
            with self._lock:
                self._processes.pop(task_id, None)
                if task_id not in self._cancelled_ids:
                    task.status = "error"
                    task.speed_mbps = 0.0
                    task.eta_sec = None
                    task.error_message = str(exc)

        self._emit_state(force=True)