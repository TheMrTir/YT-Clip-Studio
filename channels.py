"""
Saved YouTube channels and playlist browser manager (channels.json).
Uses fast flat extraction in yt-dlp (extract_flat="in_playlist") without Google API keys:
- Add channels via @handle, /channel/UC..., /c/..., or any video URL from that channel;
- Browse Videos, Shorts, Live streams, and Playlists tabs with pagination;
- Browse videos inside individual playlists;
- Search any video across a channel via /search?query=...;
- 10-minute in-memory TTL cache for instant back navigation.
"""

from __future__ import annotations

import json
import re
import threading
import time
import urllib.parse
import uuid
from pathlib import Path
from typing import Any

import yt_dlp

from downloader import format_timecode

CHANNELS_PATH = Path(__file__).resolve().parent / "channels.json"
CACHE_TTL_SEC = 600.0  # 10 minutes

VIDEO_ID_RE = re.compile(r"^[A-Za-z0-9_-]{11}$")
CHANNEL_SUFFIX_RE = re.compile(r"/(videos|shorts|streams|playlists|featured|about|community|search)/?$", re.IGNORECASE)


def _normalize_channel_input(raw_url: str) -> str:
    """Normalizes a user-supplied channel handle or URL to a valid YouTube URL."""
    text = (raw_url or "").strip()
    if not text:
        raise ValueError("Enter a YouTube channel URL or @handle.")
    if text.startswith("@"):
        return f"https://www.youtube.com/{text.split('/')[0]}"
    if not text.startswith(("http://", "https://")):
        text = "https://" + text
    return text


def _is_video_url(url: str) -> bool:
    low = url.lower()
    return ("watch?v=" in low) or ("youtu.be/" in low) or ("/shorts/" in low) or ("/live/" in low)


def _strip_channel_tab(url: str) -> str:
    clean = url.split("?")[0].rstrip("/")
    return CHANNEL_SUFFIX_RE.sub("", clean)


def _pick_avatar_url(thumbnails: list[dict[str, Any]] | None) -> str:
    """Selects a square channel avatar from yt-dlp thumbnails."""
    if not thumbnails:
        return ""
    square = [
        t for t in thumbnails
        if t.get("url") and t.get("width") and t.get("height") and abs(int(t["width"]) - int(t["height"])) <= 4
    ]
    if square:
        # Prefer avatar size around 88..250 px
        best = min(square, key=lambda t: abs(int(t.get("width") or 176) - 176))
        return str(best["url"])
    for t in reversed(thumbnails):
        if t.get("url"):
            return str(t["url"])
    return ""


def _pick_video_thumb(entry: dict[str, Any], video_id: str) -> str:
    thumbs = entry.get("thumbnails") or []
    for t in thumbs:
        w = int(t.get("width") or 0)
        if 240 <= w <= 480 and t.get("url"):
            return str(t["url"])
    for t in thumbs:
        if t.get("url"):
            return str(t["url"])
    if VIDEO_ID_RE.match(video_id):
        return f"https://i.ytimg.com/vi/{video_id}/mqdefault.jpg"
    return ""


def _parse_video_entry(entry: dict[str, Any]) -> dict[str, Any] | None:
    if not entry:
        return None
    vid = str(entry.get("id") or "")
    raw_url = str(entry.get("url") or "")

    # Filter out channel/playlist cards if returned in search results
    if vid.startswith(("UC", "PL", "UU")) or "/channel/" in raw_url or "playlist?list=" in raw_url:
        return None
    if not VIDEO_ID_RE.match(vid):
        m = re.search(r"(?:v=|/shorts/)([A-Za-z0-9_-]{11})", raw_url)
        if m:
            vid = m.group(1)
        else:
            return None

    duration = entry.get("duration")
    live_status = entry.get("live_status") or ""
    if live_status == "is_live":
        dur_str = "LIVE"
    elif duration:
        dur_str = format_timecode(float(duration))
    else:
        dur_str = ""

    return {
        "id": vid,
        "title": entry.get("title") or "YouTube Video",
        "url": f"https://www.youtube.com/watch?v={vid}",
        "duration": float(duration or 0),
        "duration_str": dur_str,
        "view_count": entry.get("view_count"),
        "thumbnail": _pick_video_thumb(entry, vid),
    }


def _parse_playlist_entry(entry: dict[str, Any]) -> dict[str, Any] | None:
    if not entry:
        return None
    pid = str(entry.get("id") or "")
    raw_url = str(entry.get("url") or "")
    if not pid:
        m = re.search(r"list=([A-Za-z0-9_-]+)", raw_url)
        pid = m.group(1) if m else ""
    if not pid:
        return None

    thumbs = entry.get("thumbnails") or []
    thumb_url = ""
    for t in thumbs:
        if t.get("url"):
            thumb_url = str(t["url"])
            break

    return {
        "id": pid,
        "title": entry.get("title") or "Playlist",
        "url": f"https://www.youtube.com/playlist?list={pid}",
        "thumbnail": thumb_url,
        "count": entry.get("playlist_count") or entry.get("n_entries"),
    }


class ChannelManager:
    """Thread-safe saved channels store (channels.json) with yt-dlp response cache."""

    def __init__(self, path: Path = CHANNELS_PATH) -> None:
        self._path = path
        self._lock = threading.Lock()
        self._cache: dict[tuple[Any, ...], tuple[float, Any]] = {}
        self._channels: list[dict[str, Any]] = []
        self._load()

    def _load(self) -> None:
        with self._lock:
            if self._path.exists():
                try:
                    raw = json.loads(self._path.read_text(encoding="utf-8"))
                    if isinstance(raw, list):
                        self._channels = [c for c in raw if isinstance(c, dict) and c.get("url")]
                        return
                except (OSError, json.JSONDecodeError):
                    pass
            self._channels = []
            self._save_unlocked()

    def _save_unlocked(self) -> None:
        self._path.write_text(
            json.dumps(self._channels, ensure_ascii=False, indent=2),
            encoding="utf-8",
        )

    def list_channels(self) -> list[dict[str, Any]]:
        with self._lock:
            return [dict(c) for c in self._channels]

    def get_channel(self, channel_id: str) -> dict[str, Any]:
        with self._lock:
            for c in self._channels:
                if c.get("id") == channel_id:
                    return dict(c)
        raise ValueError("Channel not found in saved list.")

    def remove_channel(self, channel_id: str) -> list[dict[str, Any]]:
        with self._lock:
            self._channels = [c for c in self._channels if c.get("id") != channel_id]
            self._save_unlocked()
            return [dict(c) for c in self._channels]

    def add_channel(self, raw_url: str) -> dict[str, Any]:
        """Resolves a channel from a channel or video URL and saves it to channels.json."""
        url = _normalize_channel_input(raw_url)

        # If a video URL was provided, resolve its channel URL first
        if _is_video_url(url):
            try:
                with yt_dlp.YoutubeDL({"quiet": True, "no_warnings": True, "noplaylist": True, "skip_download": True}) as ydl:
                    v_info = ydl.extract_info(url, download=False)
                ch_url = (v_info or {}).get("uploader_url") or (v_info or {}).get("channel_url")
                if not ch_url:
                    raise ValueError("Could not determine the channel for this video.")
                url = ch_url
            except Exception as exc:
                raise ValueError(f"Failed to extract channel from video URL: {exc}") from exc

        base_url = _strip_channel_tab(url)
        info: dict[str, Any] | None = None

        # Probe /videos first to retrieve title, handle, and avatar quickly
        for probe_url in (f"{base_url}/videos", base_url):
            ydl_opts: dict[str, Any] = {
                "quiet": True,
                "no_warnings": True,
                "extract_flat": "in_playlist",
                "playlist_items": "1:1",
            }
            try:
                with yt_dlp.YoutubeDL(ydl_opts) as ydl:
                    res = ydl.extract_info(probe_url, download=False)
                if res:
                    info = res
                    break
            except Exception:
                continue

        if not info:
            raise ValueError("Failed to load channel info. Please check the URL.")

        canonical_url = _strip_channel_tab(
            str(info.get("uploader_url") or info.get("channel_url") or info.get("webpage_url") or base_url)
        )
        raw_title = str(info.get("channel") or info.get("uploader") or info.get("title") or "YouTube Channel")
        clean_title = re.sub(r"\s*[-–]\s*(Videos|Shorts|Live|Playlists)$", "", raw_title, flags=re.IGNORECASE).strip()

        handle = str(info.get("uploader_id") or "")
        avatar = _pick_avatar_url(info.get("thumbnails"))
        yt_channel_id = str(info.get("channel_id") or "")

        with self._lock:
            # Avoid duplicate entries if channel is already saved
            for existing in self._channels:
                if existing.get("url", "").lower() == canonical_url.lower() or (
                    yt_channel_id and existing.get("yt_channel_id") == yt_channel_id
                ):
                    existing["title"] = clean_title
                    if avatar:
                        existing["avatar"] = avatar
                    if handle:
                        existing["handle"] = handle
                    self._save_unlocked()
                    return dict(existing)

            record = {
                "id": uuid.uuid4().hex[:10],
                "yt_channel_id": yt_channel_id,
                "title": clean_title,
                "handle": handle,
                "url": canonical_url,
                "avatar": avatar,
            }
            self._channels.append(record)
            self._save_unlocked()
            return dict(record)

    def _get_cached(self, key: tuple[Any, ...], refresh: bool) -> Any | None:
        if refresh:
            return None
        with self._lock:
            hit = self._cache.get(key)
            if hit and (time.monotonic() - hit[0]) < CACHE_TTL_SEC:
                return hit[1]
        return None

    def _set_cached(self, key: tuple[Any, ...], value: Any) -> None:
        with self._lock:
            self._cache[key] = (time.monotonic(), value)

    def fetch_channel_items(
        self,
        channel_id: str,
        tab: str = "videos",
        start: int = 1,
        count: int = 30,
        refresh: bool = False,
    ) -> dict[str, Any]:
        """Fetches a page of channel videos, shorts, streams, or playlists."""
        channel = self.get_channel(channel_id)
        safe_tab = tab if tab in ("videos", "shorts", "streams", "playlists") else "videos"
        safe_start = max(1, int(start))
        safe_count = max(1, min(60, int(count)))

        cache_key = ("ch_items", channel["url"], safe_tab, safe_start, safe_count)
        cached = self._get_cached(cache_key, refresh)
        if cached is not None:
            return cached

        target_url = f"{channel['url']}/{safe_tab}"
        end_idx = safe_start + safe_count - 1
        ydl_opts: dict[str, Any] = {
            "quiet": True,
            "no_warnings": True,
            "extract_flat": "in_playlist",
            "playlist_items": f"{safe_start}:{end_idx}",
        }

        try:
            with yt_dlp.YoutubeDL(ydl_opts) as ydl:
                info = ydl.extract_info(target_url, download=False)
        except Exception as exc:
            raise ValueError(f"Failed to load tab '{safe_tab}': {exc}") from exc

        entries = (info or {}).get("entries") or []
        items: list[dict[str, Any]] = []
        for entry in entries:
            parsed = _parse_playlist_entry(entry) if safe_tab == "playlists" else _parse_video_entry(entry)
            if parsed:
                items.append(parsed)

        result = {
            "channel": channel,
            "tab": safe_tab,
            "start": safe_start,
            "items": items,
            "has_more": len(entries) >= safe_count,
        }
        self._set_cached(cache_key, result)
        return result

    def search_channel_videos(
        self,
        channel_id: str,
        query: str,
        start: int = 1,
        count: int = 30,
        refresh: bool = False,
    ) -> dict[str, Any]:
        """Searches for videos across a specific channel by keyword."""
        channel = self.get_channel(channel_id)
        clean_q = query.strip()
        if not clean_q:
            return self.fetch_channel_items(channel_id, tab="videos", start=start, count=count, refresh=refresh)

        safe_start = max(1, int(start))
        safe_count = max(1, min(60, int(count)))
        cache_key = ("ch_search", channel["url"], clean_q.lower(), safe_start, safe_count)
        cached = self._get_cached(cache_key, refresh)
        if cached is not None:
            return cached

        encoded_q = urllib.parse.quote(clean_q)
        search_url = f"{channel['url']}/search?query={encoded_q}"
        end_idx = safe_start + safe_count - 1

        ydl_opts: dict[str, Any] = {
            "quiet": True,
            "no_warnings": True,
            "extract_flat": "in_playlist",
            "playlist_items": f"{safe_start}:{end_idx}",
        }
        try:
            with yt_dlp.YoutubeDL(ydl_opts) as ydl:
                info = ydl.extract_info(search_url, download=False)
        except Exception as exc:
            raise ValueError(f"Channel search error: {exc}") from exc

        entries = (info or {}).get("entries") or []
        items: list[dict[str, Any]] = []
        for entry in entries:
            parsed = _parse_video_entry(entry)
            if parsed:
                items.append(parsed)

        result = {
            "channel": channel,
            "query": clean_q,
            "start": safe_start,
            "items": items,
            "has_more": len(entries) >= safe_count,
        }
        self._set_cached(cache_key, result)
        return result

    def fetch_playlist_videos(
        self,
        playlist_url: str,
        start: int = 1,
        count: int = 30,
        refresh: bool = False,
    ) -> dict[str, Any]:
        """Fetches videos inside a selected playlist."""
        clean_url = playlist_url.strip()
        if not clean_url:
            raise ValueError("Playlist URL is empty.")

        m = re.search(r"list=([A-Za-z0-9_-]+)", clean_url)
        if m:
            clean_url = f"https://www.youtube.com/playlist?list={m.group(1)}"

        safe_start = max(1, int(start))
        safe_count = max(1, min(60, int(count)))
        cache_key = ("pl_items", clean_url, safe_start, safe_count)
        cached = self._get_cached(cache_key, refresh)
        if cached is not None:
            return cached

        end_idx = safe_start + safe_count - 1
        ydl_opts: dict[str, Any] = {
            "quiet": True,
            "no_warnings": True,
            "extract_flat": "in_playlist",
            "playlist_items": f"{safe_start}:{end_idx}",
        }
        try:
            with yt_dlp.YoutubeDL(ydl_opts) as ydl:
                info = ydl.extract_info(clean_url, download=False)
        except Exception as exc:
            raise ValueError(f"Failed to open playlist: {exc}") from exc

        entries = (info or {}).get("entries") or []
        items: list[dict[str, Any]] = []
        for entry in entries:
            parsed = _parse_video_entry(entry)
            if parsed:
                items.append(parsed)

        result = {
            "title": (info or {}).get("title") or "Playlist",
            "url": clean_url,
            "start": safe_start,
            "items": items,
            "has_more": len(entries) >= safe_count,
        }
        self._set_cached(cache_key, result)
        return result