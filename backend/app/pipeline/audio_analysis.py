"""Audio analysis: wrapper around `model_poc.audio_poc.main`.

Returns the scoring-shape dict plus `_aux` time series consumed by traits.compute_traits.
`audio_poc.main` already returns the exact 6 scalars `scoring.py` expects. The trait
module only uses means, so exposing each scalar as a 1-element series works fine here.
"""

from __future__ import annotations

import logging
import sys
from pathlib import Path
from typing import Optional

logger = logging.getLogger(__name__)


def analyze_audio(audio_path: Optional[str]) -> dict:
    if audio_path is None:
        raise ValueError("audio_path is required")

    BACKEND_ROOT = Path(__file__).resolve().parent.parent.parent
    model_poc_path = str(BACKEND_ROOT / "model_poc")
    if model_poc_path not in sys.path:
        sys.path.insert(0, model_poc_path)
    import audio_poc  # type: ignore

    logger.info("[audio_analysis] analysing %s", audio_path)
    result = audio_poc.main(audio_path)

    return {
        "jitter": float(result["jitter"]),
        "shimmer": float(result["shimmer"]),
        "f0_variance": float(result["f0_variance"]),
        "speech_rate_wpm": float(result["speech_rate_wpm"]),
        "arousal": float(result["arousal"]),
        "valence": float(result["valence"]),
        "_aux": {
            "valence_series": [float(result["valence"])],
            "arousal_series": [float(result["arousal"])],
            "speech_rate_series": [float(result["speech_rate_wpm"])],
        },
    }
