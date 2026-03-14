"""File and temporary directory utilities with safe cleanup."""

import shutil
import tempfile
from pathlib import Path
from typing import Optional


def create_temp_dir(prefix: str = "yt_transcribe_") -> Path:
    """Create a temporary directory. Caller is responsible for cleanup via cleanup_temp_dir."""
    return Path(tempfile.mkdtemp(prefix=prefix))


def cleanup_temp_dir(path: Optional[Path]) -> None:
    """Safely remove a temporary directory and its contents. No-op if path is None or missing."""
    if path is None:
        return
    try:
        if path.exists() and path.is_dir():
            shutil.rmtree(path, ignore_errors=True)
    except OSError:
        pass


def safe_remove_file(path: Optional[Path]) -> None:
    """Safely remove a single file. No-op if path is None or missing."""
    if path is None:
        return
    try:
        if path.exists() and path.is_file():
            path.unlink()
    except OSError:
        pass


def sanitize_filename(name: str, max_length: int = 200) -> str:
    """Make a string safe for use as a file name (no path separators or reserved chars)."""
    if not name or not isinstance(name, str):
        return "transcript"
    # Replace/reserve chars that are invalid on Windows/macOS/Linux
    for char in ('/', '\\', ':', '*', '?', '"', '<', '>', '|'):
        name = name.replace(char, ' ')
    # Collapse multiple spaces and strip
    name = ' '.join(name.split()).strip()
    if not name:
        return "transcript"
    return name[:max_length].strip() if len(name) > max_length else name


def format_duration(seconds: float) -> str:
    """Format duration in seconds as HH:MM:SS."""
    if seconds is None or seconds < 0:
        return "0:00"
    h = int(seconds) // 3600
    m = (int(seconds) % 3600) // 60
    s = int(seconds) % 60
    if h > 0:
        return f"{h}:{m:02d}:{s:02d}"
    return f"{m}:{s:02d}"
