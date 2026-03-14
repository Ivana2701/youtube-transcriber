"""YouTube metadata and audio download using yt-dlp Python API."""

from pathlib import Path
from typing import Any, Optional

import yt_dlp


MAX_DURATION_SECONDS = 2 * 3600  # 2 hours


class YouTubeMetadata:
    """Holds extracted video metadata."""

    def __init__(
        self,
        title: str,
        uploader: str,
        duration: Optional[float],
        video_id: str,
    ) -> None:
        self.title = title
        self.uploader = uploader
        self.duration = duration
        self.video_id = video_id

    @property
    def exceeds_duration_limit(self) -> bool:
        if self.duration is None:
            return False
        return self.duration > MAX_DURATION_SECONDS


def extract_metadata(url: str) -> YouTubeMetadata:
    """
    Extract metadata for a single YouTube video. Raises on invalid/unavailable video.
    """
    opts: dict[str, Any] = {
        "quiet": True,
        "no_warnings": True,
        "extract_flat": False,
        "skip_download": True,
    }
    with yt_dlp.YoutubeDL(opts) as ydl:
        try:
            info = ydl.extract_info(url, download=False, process=False)
        except yt_dlp.utils.DownloadError as e:
            msg = str(e).lower()
            if "private" in msg or "sign in" in msg or "login" in msg:
                raise ValueError("This video is private or requires sign-in.") from e
            if "unavailable" in msg or "removed" in msg or "deleted" in msg:
                raise ValueError("This video is unavailable or has been removed.") from e
            if "restricted" in msg or "disabled" in msg:
                raise ValueError("This video is restricted or embedding is disabled.") from e
            if "copyright" in msg or "blocked" in msg:
                raise ValueError("This video cannot be accessed (e.g. blocked or copyright).") from e
            raise ValueError(f"Could not access video: {e}") from e
        if not info:
            raise ValueError("No video information returned for this URL.")
        title = info.get("title") or "Unknown"
        uploader = info.get("uploader") or info.get("channel") or "Unknown"
        duration = info.get("duration")
        video_id = info.get("id") or ""
        return YouTubeMetadata(title=title, uploader=uploader, duration=duration, video_id=video_id)


def download_audio(url: str, output_dir: Path) -> Path:
    """
    Download best available audio for the video into output_dir.
    Returns path to the downloaded audio file.
    """
    out_template = str(output_dir / "%(id)s.%(ext)s")
    opts: dict[str, Any] = {
        "format": "bestaudio/best",
        "outtmpl": out_template,
        "quiet": True,
        "no_warnings": True,
        "postprocessors": [
            {
                "key": "FFmpegExtractAudio",
                "preferredcodec": "wav",
                "preferredquality": None,
            }
        ],
    }
    with yt_dlp.YoutubeDL(opts) as ydl:
        try:
            ydl.download([url])
        except yt_dlp.utils.DownloadError as e:
            msg = str(e).lower()
            if "ffmpeg" in msg or "ffprobe" in msg:
                raise RuntimeError(
                    "Audio conversion failed. Please install ffmpeg and ensure it is on your PATH."
                ) from e
            raise ValueError(f"Download failed: {e}") from e
    # FFmpegExtractAudio produces .wav; fallback to other formats if present
    for ext in ("wav", "m4a", "webm", "opus", "mp3"):
        for f in output_dir.glob(f"*.{ext}"):
            return f
    raise FileNotFoundError("Downloaded audio file was not found in the output directory.")
