"""
Agregacja surowych metryk -> 4 sub-score + daily_score.

To NIE jest mock -- to realna, heurystyczna logika scoringu dla hackathonu.
Progi normalizacji i wagi sa arbitralne ale oparte na literaturze
(PERCLOS >0.3 = zmeczenie, blink_rate <8 lub >20 = anomalia, jitter >0.02 = stres).
Trzymaj je nazwanymi stalymi zeby byly latwe do tuningu.
"""

from .scoring_weights import (
    PERCLOS_RANGE,
    BLINK_RATE_RANGE,
    F0_VAR_RANGE,
    AROUSAL_RANGE,
    JITTER_RANGE,
    STRESS_MARKERS_RANGE,
    PAUSE_RATIO_RANGE,
    FILLER_RANGE,
    SPEECH_RATE_RANGE,
    VALENCE_RANGE,
    SENTIMENT_RANGE,
    FATIGUE_WEIGHTS,
    STRESS_WEIGHTS,
    COG_LOAD_WEIGHTS,
    APATHY_WEIGHTS,
    SUBSCORE_WEIGHTS,
)
from ..models import RawFeatures, ScoreRecord


def _norm(x: float, lo: float, hi: float) -> float:
    """Linear scaling to 0..1, clamped."""
    if hi == lo:
        return 0.0
    v = (x - lo) / (hi - lo)
    return max(0.0, min(1.0, v))


def _fatigue(rf: RawFeatures) -> float:
    w = FATIGUE_WEIGHTS
    return 100 * (
        w["perclos"] * _norm(rf.perclos, *PERCLOS_RANGE)
        + w["blink_rate"] * (1 - _norm(rf.blink_rate, *BLINK_RATE_RANGE))
        + w["f0_variance"] * (1 - _norm(rf.f0_variance, *F0_VAR_RANGE))
    )


def _stress(rf: RawFeatures) -> float:
    w = STRESS_WEIGHTS
    return 100 * (
        w["arousal"] * _norm(rf.arousal, *AROUSAL_RANGE)
        + w["jitter"] * _norm(rf.jitter, *JITTER_RANGE)
        + w["stress_markers"] * _norm(rf.stress_markers, *STRESS_MARKERS_RANGE)
    )


def _cognitive_load(rf: RawFeatures) -> float:
    w = COG_LOAD_WEIGHTS
    return 100 * (
        w["pause_ratio"] * _norm(rf.pause_ratio, *PAUSE_RATIO_RANGE)
        + w["filler"] * _norm(rf.filler_count, *FILLER_RANGE)
        + w["speech_rate"] * (1 - _norm(rf.speech_rate_wpm, *SPEECH_RATE_RANGE))
    )


def _apathy(rf: RawFeatures) -> float:
    w = APATHY_WEIGHTS
    neutral_ratio = rf.emotion_distribution.get("neutral", 0.0)
    return 100 * (
        w["neutral"] * neutral_ratio
        + w["valence"] * (1 - _norm(rf.valence, *VALENCE_RANGE))
        + w["sentiment"] * (1 - _norm(rf.sentiment, *SENTIMENT_RANGE))
    )


def compute_subscores(rf: RawFeatures) -> dict[str, int]:
    return {
        "fatigue": int(round(_fatigue(rf))),
        "stress": int(round(_stress(rf))),
        "cognitive_load": int(round(_cognitive_load(rf))),
        "apathy": int(round(_apathy(rf))),
    }


def compute_daily_score(subscores: dict[str, int]) -> int:
    w = SUBSCORE_WEIGHTS
    weighted = (
        w["fatigue"] * subscores["fatigue"]
        + w["stress"] * subscores["stress"]
        + w["cognitive_load"] * subscores["cognitive_load"]
        + w["apathy"] * subscores["apathy"]
    )
    return int(round(max(0, min(100, 100 - weighted))))


def aggregate(raw_features: dict, date: str) -> ScoreRecord:
    rf = RawFeatures.model_validate(raw_features)
    subs = compute_subscores(rf)
    daily = compute_daily_score(subs)
    return ScoreRecord(
        date=date,
        daily_score=daily,
        fatigue=subs["fatigue"],
        stress=subs["stress"],
        cognitive_load=subs["cognitive_load"],
        apathy=subs["apathy"],
        raw_features=rf,
    )
