"""URL and input validation utilities."""

import re
from typing import Optional


# YouTube URL patterns: standard watch, short, embed, youtu.be
YOUTUBE_WATCH_PATTERN = re.compile(
    r"^https?://(?:www\.)?youtube\.com/watch\?v=[\w-]+(?:&[^\s]*)?$",
    re.IGNORECASE,
)
YOUTUBE_SHORT_PATTERN = re.compile(
    r"^https?://(?:www\.)?youtu\.be/[\w-]+(?:\?[^\s]*)?$",
    re.IGNORECASE,
)
YOUTUBE_EMBED_PATTERN = re.compile(
    r"^https?://(?:www\.)?youtube\.com/embed/[\w-]+(?:\?[^\s]*)?$",
    re.IGNORECASE,
)


def is_youtube_video_url(url: str) -> bool:
    """
    Return True if the string looks like a single YouTube video URL (not playlist).
    Rejects playlist URLs and non-YouTube URLs.
    """
    if not url or not isinstance(url, str):
        return False
    s = url.strip()
    if not s:
        return False
    # Reject playlists
    if "list=" in s or "playlist" in s.lower():
        return False
    return bool(
        YOUTUBE_WATCH_PATTERN.match(s)
        or YOUTUBE_SHORT_PATTERN.match(s)
        or YOUTUBE_EMBED_PATTERN.match(s)
    )


def validate_youtube_url(url: str) -> tuple[bool, Optional[str]]:
    """
    Validate YouTube URL for single-video use.
    Returns (is_valid, error_message). error_message is None when valid.
    """
    if not url or not isinstance(url, str):
        return False, "Please enter a URL."
    s = url.strip()
    if not s:
        return False, "Please enter a URL."
    if not s.startswith(("http://", "https://")):
        return False, "URL must start with http:// or https://"
    if not is_youtube_video_url(s):
        if "youtube.com" in s or "youtu.be" in s:
            return False, "Unsupported link: use a single video URL (not a playlist)."
        return False, "Please enter a valid YouTube video URL."
    return True, None
