"""
Запуск YT Clip Studio в виде полноценного настольного окна Windows (pywebview):
- Подавляет всплывающие окна консоли для всех дочерних процессов (ffmpeg, ffprobe, deno, yt-dlp);
- Отделяет окно от иконки Python на Панели задач (собственный AppUserModelID + WM_SETICON);
- Корректно работает при запуске через pythonw.exe (без черного окна консоли);
- При закрытии окна крестиком автоматически отменяет активные процессы и выключает сервер.
"""

from __future__ import annotations

import base64
import ctypes
import os
import socket
import struct
import subprocess
import sys
import threading
import time
import traceback
import zlib
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent
ICON_PATH = BASE_DIR / "app_icon.ico"
ERROR_LOG_PATH = BASE_DIR / "desktop_error.log"

# Заглушка стандартных потоков при запуске через pythonw.exe
if sys.stdin is None:
    sys.stdin = open(os.devnull, "r", encoding="utf-8")
if sys.stdout is None:
    sys.stdout = open(os.devnull, "w", encoding="utf-8")
if sys.stderr is None:
    sys.stderr = open(os.devnull, "w", encoding="utf-8")

# Запрещаем любым дочерним процессам (ffmpeg, ffprobe, deno, yt-dlp) открывать черные окна консоли
if os.name == "nt":
    _orig_popen_init = subprocess.Popen.__init__

    def _silent_popen_init(self, *args, **kwargs):  # type: ignore[no-untyped-def]
        flags = kwargs.get("creationflags", 0)
        if not (flags & (subprocess.CREATE_NEW_CONSOLE | subprocess.DETACHED_PROCESS)):
            kwargs["creationflags"] = flags | subprocess.CREATE_NO_WINDOW
        if kwargs.get("stdin") is None:
            kwargs["stdin"] = subprocess.DEVNULL
        return _orig_popen_init(self, *args, **kwargs)

    subprocess.Popen.__init__ = _silent_popen_init  # type: ignore[method-assign]

if str(BASE_DIR) not in sys.path:
    sys.path.insert(0, str(BASE_DIR))

import uvicorn  # noqa: E402

from app import app, download_manager  # noqa: E402


def _set_windows_app_id() -> None:
    """Отделяет приложение от общей группы pythonw.exe на Панели задач Windows."""
    if os.name != "nt":
        return
    try:
        ctypes.windll.shell32.SetCurrentProcessExplicitAppUserModelID("YTClipStudio.Desktop.1")
    except Exception:
        pass


def _apply_window_icon(icon_path: Path) -> None:
    """Устанавливает .ico иконку для заголовка окна, Alt+Tab и Панели задач."""
    if os.name != "nt" or not icon_path.exists():
        return
    try:
        user32 = ctypes.windll.user32
        user32.FindWindowW.argtypes = [ctypes.c_wchar_p, ctypes.c_wchar_p]
        user32.FindWindowW.restype = ctypes.c_void_p
        user32.LoadImageW.argtypes = [
            ctypes.c_void_p, ctypes.c_wchar_p, ctypes.c_uint,
            ctypes.c_int, ctypes.c_int, ctypes.c_uint,
        ]
        user32.LoadImageW.restype = ctypes.c_void_p
        user32.SendMessageW.argtypes = [
            ctypes.c_void_p, ctypes.c_uint, ctypes.c_void_p, ctypes.c_void_p,
        ]
        user32.SendMessageW.restype = ctypes.c_void_p

        hwnd = None
        for _ in range(40):
            hwnd = user32.FindWindowW(None, "YT Clip Studio")
            if hwnd:
                break
            time.sleep(0.1)
        if not hwnd:
            return

        image_icon = 1
        lr_loadfromfile = 0x00000010
        wm_seticon = 0x0080

        h_small = user32.LoadImageW(None, str(icon_path), image_icon, 16, 16, lr_loadfromfile)
        h_big = user32.LoadImageW(None, str(icon_path), image_icon, 48, 48, lr_loadfromfile)

        if h_small:
            user32.SendMessageW(hwnd, wm_seticon, 0, h_small)
        if h_big:
            user32.SendMessageW(hwnd, wm_seticon, 1, h_big)
    except Exception:
        pass


def generate_app_icon(target_path: Path = ICON_PATH) -> Path:
    """Генерирует фирменную PNG-в-ICO иконку 64x64 с кнопкой Play без сторонних библиотек."""
    size = 64
    radius = 14
    rows = bytearray()

    for y in range(size):
        rows.append(0)
        for x in range(size):
            dx = max(0, radius - x, x - (size - 1 - radius))
            dy = max(0, radius - y, y - (size - 1 - radius))
            if dx * dx + dy * dy > radius * radius:
                rows.extend((0, 0, 0, 0))
                continue

            mix = (x + y) / (2.0 * (size - 1))
            r = int(56 + (129 - 56) * mix)
            g = int(189 + (140 - 189) * mix)
            b = int(248 + (248 - 248) * mix)

            in_triangle = False
            if 19 <= y <= 45:
                t = abs(y - 32) / 13.0
                x_max = 46.0 - t * 22.0
                if 24 <= x <= x_max:
                    in_triangle = True

            if in_triangle:
                rows.extend((10, 14, 22, 255))
            else:
                rows.extend((r, g, b, 255))

    def png_chunk(chunk_type: bytes, data: bytes) -> bytes:
        crc = zlib.crc32(chunk_type + data) & 0xFFFFFFFF
        return struct.pack(">I", len(data)) + chunk_type + data + struct.pack(">I", crc)

    ihdr = struct.pack(">IIBBBBB", size, size, 8, 6, 0, 0, 0)
    idat = zlib.compress(bytes(rows), level=9)
    png_data = b"\x89PNG\r\n\x1a\n" + png_chunk(b"IHDR", ihdr) + png_chunk(b"IDAT", idat) + png_chunk(b"IEND", b"")

    ico_header = struct.pack("<HHH", 0, 1, 1)
    ico_entry = struct.pack("<BBBBHHII", size, size, 0, 0, 1, 32, len(png_data), 22)
    target_path.write_bytes(ico_header + ico_entry + png_data)
    return target_path


def _ps_escape(value: Path | str) -> str:
    return str(value).replace("'", "''")


def create_desktop_shortcut() -> Path | None:
    """Создает ярлык «YT Clip Studio» на Рабочем столе Windows."""
    if os.name != "nt":
        return None

    if not ICON_PATH.exists():
        generate_app_icon(ICON_PATH)

    python_exe = Path(sys.executable)
    pythonw_exe = python_exe.with_name("pythonw.exe")
    launcher_exe = pythonw_exe if pythonw_exe.exists() else python_exe
    desktop_script = BASE_DIR / "desktop.py"

    target_s = _ps_escape(launcher_exe)
    arg_s = '"' + _ps_escape(desktop_script) + '"'
    work_s = _ps_escape(BASE_DIR)
    icon_s = _ps_escape(ICON_PATH)

    ps_script = (
        "$desktop = [Environment]::GetFolderPath('Desktop')\n"
        "$lnkPath = Join-Path $desktop 'YT Clip Studio.lnk'\n"
        "$ws = New-Object -ComObject WScript.Shell\n"
        "$sc = $ws.CreateShortcut($lnkPath)\n"
        f"$sc.TargetPath = '{target_s}'\n"
        f"$sc.Arguments = '{arg_s}'\n"
        f"$sc.WorkingDirectory = '{work_s}'\n"
        f"$sc.IconLocation = '{icon_s},0'\n"
        "$sc.Description = 'YT Clip Studio'\n"
        "$sc.Save()\n"
        "Write-Output $lnkPath\n"
    )
    encoded = base64.b64encode(ps_script.encode("utf-16le")).decode("ascii")
    res = subprocess.run(
        ["powershell", "-NoProfile", "-ExecutionPolicy", "Bypass", "-EncodedCommand", encoded],
        capture_output=True,
        text=True,
        check=False,
    )
    out = res.stdout.strip()
    return Path(out) if out else None


def _pick_port(preferred: int = 8000) -> int:
    for candidate in (preferred, 0):
        with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
            try:
                s.bind(("127.0.0.1", candidate))
                return int(s.getsockname()[1])
            except OSError:
                continue
    return preferred


def _wait_server_ready(host: str, port: int, timeout: float = 8.0) -> bool:
    deadline = time.monotonic() + timeout
    while time.monotonic() < deadline:
        with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
            if s.connect_ex((host, port)) == 0:
                return True
        time.sleep(0.08)
    return False


def _show_error_box(message: str) -> None:
    try:
        ERROR_LOG_PATH.write_text(message, encoding="utf-8")
    except OSError:
        pass
    if os.name == "nt":
        ctypes.windll.user32.MessageBoxW(0, message, "YT Clip Studio — Ошибка запуска", 0x10)
    else:
        print(message, file=sys.stderr)


def main() -> None:
    if "--create-shortcut" in sys.argv:
        shortcut = create_desktop_shortcut()
        if shortcut:
            print(f"Ярлык создан: {shortcut}")
        return

    _set_windows_app_id()

    if not ICON_PATH.exists():
        try:
            generate_app_icon(ICON_PATH)
        except OSError:
            pass

    host = "127.0.0.1"
    port = _pick_port(8000)
    app_url = f"http://{host}:{port}"

    server_errors: list[str] = []
    config = uvicorn.Config(
        app,
        host=host,
        port=port,
        log_level="warning",
        use_colors=False,
        log_config=None,
    )
    server = uvicorn.Server(config)

    def _serve() -> None:
        try:
            server.run()
        except Exception:
            server_errors.append(traceback.format_exc())

    server_thread = threading.Thread(target=_serve, daemon=True)
    server_thread.start()

    if not _wait_server_ready(host, port):
        details = server_errors[-1] if server_errors else "Сервер не ответил вовремя."
        _show_error_box(f"Не удалось запустить локальный сервер FastAPI:\n\n{details}")
        os._exit(1)

    try:
        import webview  # type: ignore[import-not-found]
    except Exception as exc:
        _show_error_box(
            f"Не удалось загрузить модуль окна pywebview ({exc}).\n"
            "Запустите start.bat, чтобы доустановить зависимости."
        )
        server.should_exit = True
        os._exit(1)

    try:
        window = webview.create_window(
            title="YT Clip Studio",
            url=app_url,
            width=1360,
            height=860,
            min_size=(960, 640),
            background_color="#0c0e12",
        )
        window.events.shown += lambda: threading.Thread(
            target=_apply_window_icon, args=(ICON_PATH,), daemon=True
        ).start()
        webview.start()
    except Exception:
        _show_error_box(f"Ошибка окна приложения:\n\n{traceback.format_exc()}")
    finally:
        try:
            for task in download_manager.get_snapshot().get("tasks", []):
                if task.get("status") in ("queued", "downloading", "processing"):
                    download_manager.cancel_task(task["id"])
        except Exception:
            pass
        server.should_exit = True
        server_thread.join(timeout=1.5)
        os._exit(0)


if __name__ == "__main__":
    try:
        main()
    except Exception:
        _show_error_box(f"Критическая ошибка запуска:\n\n{traceback.format_exc()}")
        os._exit(1)