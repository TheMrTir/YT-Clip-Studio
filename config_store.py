"""
Модуль управления конфигурацией приложения (config.json).
"""

from __future__ import annotations

import json
import threading
from pathlib import Path
from typing import Any

BASE_DIR = Path(__file__).resolve().parent
CONFIG_PATH = BASE_DIR / "config.json"

VALID_LANGUAGES = ("ru", "en", "pl")
VALID_THEMES = ("steel", "warm", "light")


def get_default_download_dir() -> str:
    """Папка загрузок по умолчанию внутри самой папки программы."""
    default_dir = BASE_DIR / "downloads"
    default_dir.mkdir(parents=True, exist_ok=True)
    return str(default_dir)


DEFAULT_CONFIG: dict[str, Any] = {
    "download_dir": "",
    "ffmpeg_dir": "",
    "max_workers": 2,
    "last_avg_speed_mbps": 8.0,
    "language": "ru",
    "theme": "steel",
    "organize_by_folders": True,
}


class ConfigStore:
    """Потокобезопасное хранилище настроек приложения."""

    def __init__(self, path: Path = CONFIG_PATH) -> None:
        self._path = path
        self._lock = threading.Lock()
        self._data: dict[str, Any] = {}
        self.load()

    def load(self) -> dict[str, Any]:
        with self._lock:
            data = dict(DEFAULT_CONFIG)
            if self._path.exists():
                try:
                    raw = json.loads(self._path.read_text(encoding="utf-8"))
                    if isinstance(raw, dict):
                        data.update(raw)
                except (OSError, json.JSONDecodeError):
                    pass

            if not data.get("download_dir"):
                data["download_dir"] = get_default_download_dir()

            data["max_workers"] = max(1, min(4, int(data.get("max_workers", 2))))

            speed = float(data.get("last_avg_speed_mbps", 8.0))
            data["last_avg_speed_mbps"] = max(0.5, min(500.0, speed))

            if data.get("language") not in VALID_LANGUAGES:
                data["language"] = "ru"
            if data.get("theme") not in VALID_THEMES:
                data["theme"] = "steel"

            data["organize_by_folders"] = bool(data.get("organize_by_folders", True))

            self._data = data
            self._save_unlocked()
            return dict(self._data)

    def _save_unlocked(self) -> None:
        self._path.write_text(
            json.dumps(self._data, ensure_ascii=False, indent=2),
            encoding="utf-8",
        )

    def get_all(self) -> dict[str, Any]:
        with self._lock:
            return dict(self._data)

    def update(self, **kwargs: Any) -> dict[str, Any]:
        with self._lock:
            if "download_dir" in kwargs and kwargs["download_dir"] is not None:
                folder = str(kwargs["download_dir"]).strip()
                if folder:
                    Path(folder).mkdir(parents=True, exist_ok=True)
                    self._data["download_dir"] = folder

            if "ffmpeg_dir" in kwargs and kwargs["ffmpeg_dir"] is not None:
                self._data["ffmpeg_dir"] = str(kwargs["ffmpeg_dir"]).strip()

            if "max_workers" in kwargs and kwargs["max_workers"] is not None:
                self._data["max_workers"] = max(1, min(4, int(kwargs["max_workers"])))

            if "last_avg_speed_mbps" in kwargs and kwargs["last_avg_speed_mbps"] is not None:
                speed = float(kwargs["last_avg_speed_mbps"])
                self._data["last_avg_speed_mbps"] = round(max(0.5, min(500.0, speed)), 2)

            if "language" in kwargs and kwargs["language"] in VALID_LANGUAGES:
                self._data["language"] = kwargs["language"]

            if "theme" in kwargs and kwargs["theme"] in VALID_THEMES:
                self._data["theme"] = kwargs["theme"]

            if "organize_by_folders" in kwargs and kwargs["organize_by_folders"] is not None:
                self._data["organize_by_folders"] = bool(kwargs["organize_by_folders"])

            self._save_unlocked()
            return dict(self._data)

    def record_measured_speed(self, measured_mbps: float) -> float:
        if measured_mbps <= 0.1:
            return self.get_all()["last_avg_speed_mbps"]
        with self._lock:
            old = float(self._data.get("last_avg_speed_mbps", 8.0))
            updated = round(old * 0.6 + measured_mbps * 0.4, 2)
            self._data["last_avg_speed_mbps"] = max(0.5, min(500.0, updated))
            self._save_unlocked()
            return self._data["last_avg_speed_mbps"]