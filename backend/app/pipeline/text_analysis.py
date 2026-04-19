"""Text analysis: pauses, fillers, MentalRoBERTa sentiment.

Whisper transcription is performed upstream by `runner.py` (shared with audio).
"""

from __future__ import annotations

import logging
import re
import sys
from pathlib import Path
from typing import Optional

logger = logging.getLogger(__name__)

PAUSE_THRESHOLD_SEC = 0.5
FILLER_PATTERN = re.compile(r"\b(?:y{2,}m?|h{2,}m+|u+h+|u+m+)\b", re.IGNORECASE)

# Labels from MentalRoBERTa that count as stress signal. The published head
# is a masked-LM by default, but fine-tuned classifier variants ship with
# labels like these; we treat unknown-label probabilities as noise.
_NEGATIVE_LABEL_TOKENS = (
    "depress",
    "anxi",
    "suicid",
    "stress",
    "negative",
    "sad",
    "panic",
    "anger",
    "fear",
)


def _reduce_mental(dist: dict[str, float]) -> tuple[float, float]:
    """Return (stress_markers in [0,1], sentiment in [-1,1])."""
    if not dist:
        return 0.0, 0.0
    neg = 0.0
    for label, prob in dist.items():
        ll = label.lower()
        if any(tok in ll for tok in _NEGATIVE_LABEL_TOKENS):
            neg += float(prob)
    neg = max(0.0, min(1.0, neg))
    sentiment = 1.0 - 2.0 * neg
    return round(neg, 4), round(sentiment, 4)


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


def _run_mental_roberta(transcript: str) -> dict[str, float]:
    """Return dict {label -> probability} or empty dict if model unavailable."""
    import torch

    from . import model_loader

    tm = model_loader.get_mental_roberta()
    if tm is None or not transcript.strip():
        return {}

    tokenizer, model = tm
    inputs = tokenizer(transcript, return_tensors="pt", truncation=True, padding=True)
    with torch.no_grad():
        logits = model(**inputs).logits
    probs = torch.softmax(logits, dim=1)[0].cpu().numpy()
    id2label = model.config.id2label or {}
    return {str(id2label.get(i, f"label_{i}")): float(p) for i, p in enumerate(probs)}


def analyze_text(
    transcript: Optional[str] = None,
    timestamps: Optional[list[dict]] = None,
) -> dict:
    transcript = transcript or ""
    timestamps = timestamps or []

    BACKEND_ROOT = Path(__file__).resolve().parent.parent.parent
    mp_path = str(BACKEND_ROOT / "model_poc")
    if mp_path not in sys.path:
        sys.path.insert(0, mp_path)

    pause_ratio = _pause_ratio(timestamps)
    filler_count = _fillers(transcript)
    mental_dist = _run_mental_roberta(transcript)
    stress_markers, sentiment = _reduce_mental(mental_dist)

    logger.info(
        "[text_analysis] pauses=%.3f fillers=%d stress=%.3f sentiment=%.3f",
        pause_ratio,
        filler_count,
        stress_markers,
        sentiment,
    )

    return {
        "pause_ratio": round(float(pause_ratio), 4),
        "filler_count": int(filler_count),
        "stress_markers": float(stress_markers),
        "sentiment": float(sentiment),
        "_aux": {
            "mental_distribution": mental_dist,
        },
    }
