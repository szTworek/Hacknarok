"""Tiny ffmpeg helpers to split an uploaded WebM into audio + frames."""

from __future__ import annotations

import logging
import shutil
import subprocess
import tempfile
from pathlib import Path

logger = logging.getLogger(__name__)


def _ffmpeg_exe() -> str:
    exe = shutil.which("ffmpeg")
    if exe is None:
        raise RuntimeError(
            "ffmpeg not found on PATH. Install it from https://ffmpeg.org/ "
            "or `choco install ffmpeg` / `brew install ffmpeg`."
        )
    return exe


def extract_audio(video_path: str, target_sr: int = 16000) -> str:
    """Decode the video track to a 16 kHz mono WAV in a temp file. Returns the WAV path."""
    src = Path(video_path).resolve()
    if not src.exists():
        raise FileNotFoundError(src)

    out = Path(tempfile.mkstemp(prefix="audio_", suffix=".wav")[1])
    cmd = [
        _ffmpeg_exe(),
        "-y",
        "-i",
        src.as_posix(),
        "-vn",
        "-ac",
        "1",
        "-ar",
        str(target_sr),
        "-sample_fmt",
        "s16",
        out.as_posix(),
    ]
    logger.info("[ffmpeg] extract_audio %s -> %s", src.name, out.name)
    subprocess.run(cmd, check=True, capture_output=True)
    return out.as_posix()


def extract_frames(video_path: str, fps: int = 5) -> str:
    """Dump video frames at `fps` FPS into a temp directory. Returns the dir path."""
    src = Path(video_path).resolve()
    if not src.exists():
        raise FileNotFoundError(src)

    out_dir = Path(tempfile.mkdtemp(prefix="frames_"))
    cmd = [
        _ffmpeg_exe(),
        "-y",
        "-i",
        src.as_posix(),
        "-vf",
        f"fps={fps}",
        "-q:v",
        "3",
        (out_dir / "frame_%05d.jpg").as_posix(),
    ]
    logger.info("[ffmpeg] extract_frames %s -> %s @ %d fps", src.name, out_dir, fps)
    subprocess.run(cmd, check=True, capture_output=True)
    return out_dir.as_posix()


def probe_duration(video_path: str) -> float:
    """Return the duration of a media file in seconds (via ffprobe)."""
    ffprobe = shutil.which("ffprobe")
    if ffprobe is None:
        return 0.0
    cmd = [
        ffprobe,
        "-v",
        "error",
        "-show_entries",
        "format=duration",
        "-of",
        "default=noprint_wrappers=1:nokey=1",
        Path(video_path).as_posix(),
    ]
    try:
        res = subprocess.run(cmd, check=True, capture_output=True, text=True)
        return float(res.stdout.strip() or 0.0)
    except (subprocess.CalledProcessError, ValueError):
        return 0.0
