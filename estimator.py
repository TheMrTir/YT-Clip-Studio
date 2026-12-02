"""
Модуль прогнозирования веса файла и времени скачивания до старта загрузки.

Как работает оценка веса:
1. Если в метаданных yt-dlp известен точный или примерный размер всего видео
   (filesize / filesize_approx) и общая длительность ролика — считаем пропорцию:
   (вес_видео + вес_аудио) * (длительность_фрагмента / длительность_видео).
2. Если размер неизвестен, берем суммарный битрейт потоков (vbr + abr или tbr в кбит/с)
   и умножаем на длительность отрезка.
3. Если yt-dlp не отдал битрейт для редкого формата — используем честный эвристический
   ориентир по разрешению (4K, 1080p, 720p и т.д.).
"""

from __future__ import annotations

from typing import Any

# Типичные суммарные битрейты YouTube (в кбит/с) на случай отсутствия метаданных
FALLBACK_BITRATE_KBPS: dict[str, float] = {
    "2160p": 35000.0,
    "1440p": 18000.0,
    "1080p60": 10500.0,
    "1080p": 6000.0,
    "720p": 3200.0,
    "480p": 1500.0,
    "360p": 800.0,
    "audio_mp3": 192.0,
    "audio_m4a": 130.0,
}


def format_bytes_human(num_bytes: float) -> str:
    """Форматирует байты в читаемый вид (КБ / МБ / ГБ)."""
    if num_bytes <= 0:
        return "0 МБ"
    mb = num_bytes / (1024 * 1024)
    if mb >= 1024:
        return f"{mb / 1024:.2f} ГБ"
    if mb >= 10:
        return f"{mb:.0f} МБ"
    if mb >= 1:
        return f"{mb:.1f} МБ"
    kb = num_bytes / 1024
    return f"{kb:.0f} КБ"


def estimate_media_download(
    clip_duration_sec: float,
    total_duration_sec: float,
    quality_option: dict[str, Any],
    avg_speed_mbps: float = 8.0,
    accurate_cut: bool = False,
) -> dict[str, Any]:
    """
    Вычисляет прогноз размера файла и времени скачивания.

    Параметры:
    - clip_duration_sec: длительность скачиваемого отрезка (или всего видео), сек.
    - total_duration_sec: полная длительность исходного видео на YouTube, сек.
    - quality_option: словарь выбранного пресета качества из analyze_video().
    - avg_speed_mbps: сохраненная средняя скорость интернета (МБ/с).
    - accurate_cut: включен ли точный режим перекодировки (--force-keyframes-at-cuts).
    """
    duration = max(0.5, float(clip_duration_sec))
    quality_id = str(quality_option.get("id", "1080p"))
    is_audio = bool(quality_option.get("is_audio", False))

    total_bytes = float(quality_option.get("total_bytes") or 0)
    bitrate_kbps = float(quality_option.get("total_kbps") or 0)

    confidence = "medium"
    estimated_bytes = 0.0

    # Способ 1: пропорция от известного размера потока
    if total_bytes > 0 and total_duration_sec > 0 and quality_id != "audio_mp3":
        ratio = min(1.0, duration / total_duration_sec)
        estimated_bytes = total_bytes * ratio
        confidence = "high"
        # Вычислим эффективный битрейт для отображения пользователю
        bitrate_kbps = (total_bytes * 8.0) / total_duration_sec / 1000.0
    # Способ 2: расчет по битрейту потока (tbr / vbr + abr)
    elif bitrate_kbps > 0:
        estimated_bytes = (bitrate_kbps * 1000.0 / 8.0) * duration
        confidence = "medium"
    # Способ 3: эвристика по разрешению
    else:
        bitrate_kbps = FALLBACK_BITRATE_KBPS.get(quality_id, 5000.0)
        estimated_bytes = (bitrate_kbps * 1000.0 / 8.0) * duration
        confidence = "low"

    # В режиме MP3 перекодировка идет в постоянный битрейт 192 kbps
    if quality_id == "audio_mp3":
        bitrate_kbps = 192.0
        estimated_bytes = (bitrate_kbps * 1000.0 / 8.0) * duration
        confidence = "high"

    # Пояснение точности для честного отображения в интерфейсе
    if quality_id == "audio_mp3":
        note = "CBR 192 kbps"
    elif confidence == "high":
        note = "VBR ±10–15%"
    elif confidence == "medium":
        note = "VBR ±15%"
    else:
        note = "ориентир ±25%"

    human_size = f"~{format_bytes_human(estimated_bytes)} ({note})"
    estimated_mb = round(estimated_bytes / (1024 * 1024), 2)

    # Оценка времени скачивания по средней скорости пользователя (МБ/с)
    safe_speed = max(0.5, float(avg_speed_mbps))
    download_sec = estimated_mb / safe_speed

    # В точном режиме FFmpeg дополнительно перекодирует видеокадры, это занимает время
    encode_overhead_sec = 0.0
    if accurate_cut and not is_audio:
        height = int(quality_option.get("height") or 1080)
        factor = 0.65 if height >= 2160 else (0.35 if height >= 1080 else 0.2)
        encode_overhead_sec = duration * factor + 2.0
    else:
        # Небольшой запас на рукопожатие yt-dlp/ffmpeg и сборку контейнера
        encode_overhead_sec = 2.0

    estimated_time_sec = max(1, round(download_sec + encode_overhead_sec))

    return {
        "estimated_bytes": int(estimated_bytes),
        "estimated_mb": estimated_mb,
        "human_size": human_size,
        "bitrate_kbps": round(bitrate_kbps),
        "confidence": confidence,
        "estimated_time_sec": estimated_time_sec,
    }