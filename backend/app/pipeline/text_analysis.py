"""Text analysis: pauses + fillers from Whisper word timestamps.

Whisper transcription is performed upstream by `runner.py` (shared with audio).
"""

from __future__ import annotations

import logging
import re
from typing import Optional

logger = logging.getLogger(__name__)

PAUSE_THRESHOLD_SEC = 0.5
FILLER_PATTERN = re.compile(r"\b(?:y{2,}m?|h{2,}m+|u+h+|u+m+)\b", re.IGNORECASE)


def _fillers(text: str) -> int:
    return len(FILLER_PATTERN.findall(text or ""))


def _pause_ratio(timestamps: list[dict]) -> float:
    cleaned: list[tuple[float, float]] = []
    for item in timestamps or []:
        start = item.get("start")
        end = item.get("end")
        if start is None or end is None:
            continue
        cleaned.append((float(start), float(end)))
    cleaned.sort(key=lambda it: it[0])
    if len(cleaned) < 2:
        return 0.0

    total_pause = 0.0
    for (_, prev_end), (next_start, _) in zip(cleaned, cleaned[1:]):
        gap = next_start - prev_end
        if gap > PAUSE_THRESHOLD_SEC:
            total_pause += gap

    duration = max(cleaned[-1][1] - cleaned[0][0], 0.0)
    if duration <= 0:
        return 0.0
    return float(total_pause / duration)


def analyze_text(
    transcript: Optional[str] = None,
    timestamps: Optional[list[dict]] = None,
) -> dict:
    transcript = transcript or ""
    timestamps = timestamps or []

    pause_ratio = _pause_ratio(timestamps)
    filler_count = _fillers(transcript)

    logger.info(
        "[text_analysis] pauses=%.3f fillers=%d",
        pause_ratio,
        filler_count,
    )

    return {
        "pause_ratio": round(float(pause_ratio), 4),
        "filler_count": int(filler_count),
    }
