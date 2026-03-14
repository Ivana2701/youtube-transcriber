"""
YouTube Video Transcriber — convert a single public YouTube video's audio to text.
Uses yt-dlp for metadata/audio and faster-whisper for local transcription.
"""

import streamlit as st

from services.youtube_service import (
    MAX_DURATION_SECONDS,
    YouTubeMetadata,
    download_audio,
    extract_metadata,
)
from services.transcription_service import MODEL_SIZES, get_device, transcribe
from utils.files import cleanup_temp_dir, create_temp_dir, format_duration, sanitize_filename
from utils.validators import validate_youtube_url


def check_dependencies() -> tuple[bool, list[str]]:
    """Verify critical dependencies and return (all_ok, list of missing/warnings)."""
    issues: list[str] = []
    try:
        import yt_dlp  # noqa: F401
    except ImportError:
        issues.append("yt-dlp is not installed. Run: pip install yt-dlp")
    try:
        import faster_whisper  # noqa: F401
    except ImportError:
        issues.append("faster-whisper is not installed. Run: pip install faster-whisper")
    try:
        import torch  # noqa: F401
    except ImportError:
        issues.append("PyTorch is not installed. Run: pip install torch")
    return len(issues) == 0, issues


def run_startup_checks() -> None:
    """Show dependency warnings in sidebar if any."""
    ok, issues = check_dependencies()
    if not ok:
        with st.sidebar:
            st.error("Missing dependencies")
            for msg in issues:
                st.markdown(f"- {msg}")
            st.caption("Install all dependencies from requirements.txt and restart the app.")


def init_session_state() -> None:
    """Initialize session state keys used for transcript and metadata."""
    if "transcript_text" not in st.session_state:
        st.session_state.transcript_text = ""
    if "transcript_srt" not in st.session_state:
        st.session_state.transcript_srt = ""
    if "video_metadata" not in st.session_state:
        st.session_state.video_metadata = None
    if "last_url" not in st.session_state:
        st.session_state.last_url = ""


def main() -> None:
    """Main Streamlit app entrypoint."""
    st.set_page_config(page_title="YouTube Transcriber", layout="wide")
    run_startup_checks()
    init_session_state()

    st.title("YouTube Video Transcriber")
    st.markdown(
        "Paste a **single** public YouTube video URL below. The app will download the audio "
        "and transcribe it locally (no API keys). Only use videos you have permission to transcribe."
    )

    url_input = st.text_input(
        "YouTube video URL",
        placeholder="https://www.youtube.com/watch?v=...",
        value="",
        key="url_input",
    )

    with st.sidebar:
        st.subheader("Options")
        language_choice = st.selectbox(
            "Language",
            options=["auto", "en", "es", "fr", "de", "it", "pt", "ru", "ja", "zh", "ko", "ar", "hi"],
            index=0,
            help="Auto-detect or choose the spoken language.",
        )
        model_size = st.selectbox(
            "Model size",
            options=list(MODEL_SIZES),
            index=1,
            help="Larger models are more accurate but slower. 'base' or 'small' are good defaults.",
        )
        include_timestamps = st.checkbox(
            "Include timestamps",
            value=True,
            help="Enable to get SRT and timestamped output.",
        )
        device = get_device()
        st.caption(f"Using device: **{device}**")

    transcribe_clicked = st.button("Transcribe", type="primary")

    if transcribe_clicked:
        valid, err_msg = validate_youtube_url(url_input)
        if not valid:
            st.error(err_msg)
            st.stop()

        temp_dir = None
        try:
            st.status("Validating URL...", state="running")
            # Already validated above
            st.status("Fetching video metadata...", state="running")
            meta = extract_metadata(url_input)
            st.session_state.video_metadata = meta

            if meta.exceeds_duration_limit:
                st.error(
                    f"This video is longer than {MAX_DURATION_SECONDS // 3600} hours. "
                    "Please use a shorter video (max 2 hours)."
                )
                st.stop()

            st.success(f"**{meta.title}** — {meta.uploader}")
            if meta.duration is not None:
                st.caption(f"Duration: {format_duration(meta.duration)}")

            temp_dir = create_temp_dir()
            with st.status("Downloading audio...", state="running"):
                audio_path = download_audio(url_input, temp_dir)
            st.success("Audio downloaded.")

            with st.status("Transcribing... This may take a while.", state="running"):
                lang = None if language_choice == "auto" else language_choice
                plain_text, srt_content = transcribe(
                    audio_path,
                    model_size=model_size,
                    language=lang,
                    include_timestamps=include_timestamps,
                )
            st.success("Transcription complete.")

            if not plain_text or not plain_text.strip():
                st.warning("The transcript is empty. The audio might be silent or in an unsupported format.")
            else:
                st.session_state.transcript_text = plain_text
                st.session_state.transcript_srt = srt_content
                st.session_state.last_url = url_input

        except ValueError as e:
            st.error(str(e))
        except RuntimeError as e:
            st.error(str(e))
        except FileNotFoundError as e:
            st.error(str(e))
        except Exception as e:
            st.error(f"An error occurred: {e}")
        finally:
            if temp_dir is not None:
                cleanup_temp_dir(temp_dir)

    # Show last result metadata if we have a transcript
    if st.session_state.transcript_text and st.session_state.video_metadata:
        meta = st.session_state.video_metadata
        st.subheader("Transcript")
        st.caption(f"Video: **{meta.title}** — {meta.uploader}")
        st.text_area(
            "Transcription result",
            value=st.session_state.transcript_text,
            height=400,
            key="transcript_display",
            label_visibility="collapsed",
        )
        safe_title = sanitize_filename(meta.title)
        txt_filename = f"{safe_title}.txt"
        srt_filename = f"{safe_title}.srt"
        col1, col2 = st.columns(2)
        with col1:
            st.download_button(
                "Download as TXT",
                data=st.session_state.transcript_text,
                file_name=txt_filename,
                mime="text/plain",
                key="dl_txt",
            )
        with col2:
            if st.session_state.transcript_srt:
                st.download_button(
                    "Download as SRT",
                    data=st.session_state.transcript_srt,
                    file_name=srt_filename,
                    mime="application/x-subrip",
                    key="dl_srt",
                )
            else:
                st.caption("Enable “Include timestamps” and transcribe again for SRT download.")


if __name__ == "__main__":
    main()
