"""Standalone PoC for Krok 5 - Analiza tekstu.

Run:
    python app.py sample.wav

This file is intentionally separate from the FastAPI app so the PoC does not
change the production pipeline.
"""

from __future__ import annotations

import argparse
import json
import re
from functools import lru_cache
from pathlib import Path
from typing import List

import torch
import whisper


WHISPER_CPU_MODEL = "small"
WHISPER_GPU_MODEL = "large-v3"
PAUSE_THRESHOLD_SEC = 0.5

FILLER_PATTERN = re.compile(r"\b(?:y{2,}m?|h{2,}m+|u+h+|u+m+)\b", re.IGNORECASE)


@lru_cache(maxsize=1)
def load_whisper_model() -> whisper.Whisper:
    """Load Whisper once and reuse it across calls."""

    model_name = WHISPER_GPU_MODEL if torch.cuda.is_available() else WHISPER_CPU_MODEL
    device = "cuda" if torch.cuda.is_available() else "cpu"
    return whisper.load_model(model_name, device=device)


def transcribe_audio(path: str) -> dict:
    """Transcribe audio with Whisper and return full text plus word timestamps."""

    audio_path = Path(path)
    if not audio_path.exists():
        raise FileNotFoundError(f"Audio file not found: {path}")

    model = load_whisper_model()
    result = model.transcribe(
        audio_path.as_posix(),
        word_timestamps=True,
        fp16=torch.cuda.is_available(),
        condition_on_previous_text=False,
        verbose=False,
    )

    transcript_text = (result.get("text") or "").strip()
    timestamp_items: List[dict] = []

    for segment in result.get("segments", []):
        words = segment.get("words") or []
        if words:
            for word in words:
                start = word.get("start")
                end = word.get("end")
                token = (word.get("word") or "").strip()
                if start is None or end is None or not token:
                    continue
                timestamp_items.append(
                    {
                        "word": token,
                        "start": float(start),
                        "end": float(end),
                        "approximate": False,
                    }
                )

    if not timestamp_items:
        for segment in result.get("segments", []):
            start = segment.get("start")
            end = segment.get("end")
            token = (segment.get("text") or "").strip()
            if start is None or end is None or not token:
                continue
            timestamp_items.append(
                {
                    "word": token,
                    "start": float(start),
                    "end": float(end),
                    "approximate": True,
                }
            )

    return {
        "transcript": transcript_text,
        "timestamps": timestamp_items,
    }


def extract_pauses(transcript_with_timestamps: dict) -> float:
    """Compute pause ratio from consecutive timestamp gaps greater than 500 ms."""

    timestamps = transcript_with_timestamps.get("timestamps", [])
    cleaned: List[tuple[float, float]] = []
    for item in timestamps:
        start = item.get("start")
        end = item.get("end")
        if start is None or end is None:
            continue
        cleaned.append((float(start), float(end)))

    cleaned.sort(key=lambda item: item[0])
    if len(cleaned) < 2:
        return 0.0

    total_pause = 0.0
    for (_, previous_end), (next_start, _) in zip(cleaned, cleaned[1:]):
        pause = next_start - previous_end
        if pause > PAUSE_THRESHOLD_SEC:
            total_pause += pause

    speech_duration = max(cleaned[-1][1] - cleaned[0][0], 0.0)
    if speech_duration <= 0:
        return 0.0

    return float(total_pause / speech_duration)


def count_fillers(text: str) -> int:
    """Count filler words and obvious elongated filler variants."""

    return len(FILLER_PATTERN.findall(text))


def main(path: str) -> str:
    """Run the PoC and print only transcript text."""

    transcription = transcribe_audio(path)
    transcript_text = transcription["transcript"]
    print(transcript_text)
    return transcript_text


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Krok 5 PoC - analiza tekstu ze speech transcript")
    parser.add_argument("audio_path", type=str, help="Path to the input audio file")
    args = parser.parse_args()
    main(args.audio_path)