# YouTube Video Transcriber

A local app that takes a single public YouTube video URL and converts the video’s spoken audio into a text transcript. No paid APIs or API keys required. Uses **Streamlit** for the UI, **yt-dlp** for metadata and audio download, and **faster-whisper** for transcription. Runs on CPU by default and uses CUDA automatically if available.

## What it does

- Accepts one YouTube video URL (no playlists).
- Validates the URL and shows clear errors for invalid or unsupported links.
- Shows video metadata (title, channel/uploader, duration) before transcribing.
- Downloads the best available audio to a temporary folder.
- Transcribes the audio locally with configurable language and model size.
- Displays the transcript in the UI and lets you download it as **.txt** or **.srt** (when timestamps are enabled).
- Cleans up temporary files after each run.
- Supports videos up to 2 hours; longer videos are rejected with a message.

## Setup

### 1. Create and activate a virtual environment

**Windows (PowerShell):**

```bash
python -m venv venv
.\venv\Scripts\Activate.ps1
```

**Windows (cmd):**

```bash
python -m venv venv
venv\Scripts\activate.bat
```

**macOS / Linux:**

```bash
python3 -m venv venv
source venv/bin/activate
```

Use Python 3.11 or newer. If `python` or `python3` points to an older version, install 3.11+ and use that executable (e.g. `python3.11 -m venv venv`).

### 2. Install dependencies

From the project root (with the virtual environment activated):

```bash
pip install -r requirements.txt
```

### 3. Install ffmpeg

The app uses **ffmpeg** (via yt-dlp) to convert downloaded audio to WAV. Install it and ensure it is on your PATH.

- **Windows:** Download from [ffmpeg.org](https://ffmpeg.org/download.html) or use `winget install ffmpeg`, then add the `bin` folder to your PATH.
- **macOS:** `brew install ffmpeg`
- **Linux (Debian/Ubuntu):** `sudo apt install ffmpeg`  
  **Fedora:** `sudo dnf install ffmpeg`

### 4. Run the app

```bash
streamlit run app.py
```

The app opens in your browser (usually at http://localhost:8501).

## Usage

1. Paste a single **public** YouTube video URL in the text input.
2. Optionally adjust **Options** in the sidebar: language (auto or manual), model size (tiny/base/small/medium), and whether to include timestamps.
3. Click **Transcribe**.
4. Wait for metadata, download, and transcription to finish.
5. Read the transcript in the text area and use **Download as TXT** or **Download as SRT** (SRT only when “Include timestamps” is enabled).

## Troubleshooting

- **“Missing dependencies” in sidebar:** Run `pip install -r requirements.txt` and restart the app.
- **“Please install ffmpeg” / “Audio conversion failed”:** Install ffmpeg and ensure it is on your PATH. Test with `ffmpeg -version` in a terminal.
- **“This video is private/unavailable/restricted”:** The app only works with public videos. Use a link that plays in an incognito window without signing in.
- **Transcription very slow:** Use a smaller model (e.g. `tiny` or `base`) or enable CUDA if you have a supported GPU and PyTorch with CUDA installed.
- **Empty transcript:** The clip may be silent, very short, or in a format/language the model handles poorly. Try another video or a different language setting.
- **Streamlit “Rerun” or widget state:** Transcript and metadata are kept in session state so they persist across reruns until you transcribe again or refresh the page.

## Legal and terms

Use only **public** videos that you have permission or rights to transcribe. Do not use the app to bypass access controls, DRM, or platform terms. The app does not support authentication, private content, or paid/restricted videos.
