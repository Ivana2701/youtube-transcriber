"""Local transcription using faster-whisper."""

from pathlib import Path
from typing import Optional

from faster_whisper import WhisperModel


MODEL_SIZES = ("tiny", "base", "small", "medium")


def get_device() -> str:
    """Return 'cuda' if available, else 'cpu'."""
    try:
        import torch
        if torch.cuda.is_available():
            return "cuda"
    except Exception:
        pass
    return "cpu"


def transcribe(
    audio_path: Path,
    model_size: str = "base",
    language: Optional[str] = None,
    include_timestamps: bool = True,
) -> tuple[str, str]:
    """
    Transcribe audio file to text.
    Returns (plain_text, srt_content). srt_content is empty if include_timestamps is False.
    """
    if model_size not in MODEL_SIZES:
        model_size = "base"
    device = get_device()
    model = WhisperModel(model_size, device=device, compute_type="float32" if device == "cpu" else "float16")
    segments, info = model.transcribe(
        str(audio_path),
        language=None if (language == "auto" or not language) else language,
        word_timestamps=include_timestamps,
        vad_filter=True,
    )
    segment_list = list(segments)
    if not segment_list:
        return "", ""

    lines: list[str] = []
    srt_lines: list[str] = []
    for i, seg in enumerate(segment_list, start=1):
        text = (seg.text or "").strip()
        if text:
            lines.append(text)
        if include_timestamps and text:
            start = seg.start
            end = seg.end
            srt_lines.append(str(i))
            srt_lines.append(f"{_sec_to_srt(start)} --> {_sec_to_srt(end)}")
            srt_lines.append(text)
            srt_lines.append("")

    plain_text = "\n".join(lines).strip()
    srt_content = "\n".join(srt_lines).strip() if srt_lines else ""
    return plain_text, srt_content


def _sec_to_srt(seconds: float) -> str:
    """Convert seconds to SRT timestamp HH:MM:SS,mmm."""
    h = int(seconds // 3600)
    m = int((seconds % 3600) // 60)
    s = int(seconds % 60)
    ms = int((seconds % 1) * 1000)
    return f"{h:02d}:{m:02d}:{s:02d},{ms:03d}"
