"""Port of `backend/heuristic.py` to a pure function.

Computes 7 personality-esque traits in [0..1] from raw session signals.
"""

from __future__ import annotations

from typing import Iterable

import numpy as np

from ..models import Traits


def _safe_mean(x: Iterable[float]) -> float:
    xs = list(x)
    return float(np.mean(xs)) if xs else 0.0


def _blink_focus_factor(blink_rate_per_min: float) -> float:
    optimal = 15.0
    sigma = 10.0
    return float(np.exp(-((blink_rate_per_min - optimal) ** 2) / (2 * sigma ** 2)))


def compute_traits(
    *,
    valence_series: list[float],
    arousal_series: list[float],
    speech_rate_series: list[float],
    ear_values: list[float],
    blink_count: int,
    blink_durations: list[float],
    duration_s: float,
    emotion_counts_8: dict[str, int],
    emotion_distribution_8: dict[str, float],
    mental_distribution: dict[str, float],
) -> Traits:
    duration_s = max(float(duration_s), 1e-6)

    valence_mean = _safe_mean(valence_series)
    arousal_mean = _safe_mean(arousal_series)
    speech_mean = _safe_mean(speech_rate_series)

    ear_mean = _safe_mean(ear_values)
    ear_std = float(np.std(ear_values)) if ear_values else 0.0

    total_emotions = max(sum(emotion_counts_8.values()), 1)
    counts = emotion_counts_8

    blink_rate_per_min = (blink_count / duration_s) * 60.0
    avg_blink_duration = _safe_mean(blink_durations)
    blink_factor = _blink_focus_factor(blink_rate_per_min)

    blink_weight = 0.2 if duration_s < 10 else 0.7
    ear_component = float(np.clip(ear_mean / 0.4, 0, 1))
    stability = 1 - float(np.clip(ear_std / 0.05, 0, 1))
    focus_score = (
        (1 - blink_weight) * ear_component
        + blink_weight * (ear_component * blink_factor)
    )
    focus_score *= 0.7 + 0.3 * stability
    focus_score = float(np.clip(focus_score, 0, 1))

    fatigue_score = float(
        np.clip(
            (1 - blink_factor) * 0.7 + avg_blink_duration * 2,
            0,
            1,
        )
    )

    emotional_stability = 1 - (
        (
            counts.get("anger", 0)
            + counts.get("fear", 0)
            + counts.get("disgust", 0)
            + counts.get("sad", 0)
        )
        / total_emotions
    )
    expressiveness = (counts.get("happy", 0) + counts.get("surprise", 0)) / total_emotions

    raw = {
        "positivity": float(np.clip((valence_mean + 1) / 2 if valence_mean < 0 else valence_mean, 0, 1)),
        "energy": float(np.clip(arousal_mean, 0, 1)),
        "engagement": float(np.clip(speech_mean / 150.0, 0, 1)),
        "focus": focus_score,
        "emotional_stability": float(np.clip(emotional_stability, 0, 1)),
        "expressiveness": float(np.clip(expressiveness, 0, 1)),
        "fatigue": fatigue_score,
    }

    return Traits(
        **raw,
        emotion_distribution_8={k: float(v) for k, v in emotion_distribution_8.items()},
        mental_distribution={k: float(v) for k, v in mental_distribution.items()},
    )
