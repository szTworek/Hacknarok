"""
Agregacja surowych metryk -> 4 sub-score + daily_score.

Wzory zaportowane z `backend/heuristic.py` (gałąź multimodal_features) —
psychologiczne konstrukty Stress/Fatigue/CognitiveLoad/Apathy.

N (negative sentiment) i C (cognitive complexity) pochodzą z `gemini_service.summarize_day`
(cherry-pick z gałęzi frontend) i wchodzą bezpośrednio do wzorów Stress i CognitiveLoad.

Radar 7-cech (traits.py) zostaje jako secondary display — renderowany obok sub-score'ow.
"""

from .scoring_weights import (
    AROUSAL_RANGE,
    BLINK_DURATION_RANGE,
    EAR_RANGE,
    SPEECH_RATE_RANGE,
    VALENCE_RANGE,
    STRESS_WEIGHTS,
    FATIGUE_WEIGHTS,
    COG_LOAD_WEIGHTS,
    APATHY_WEIGHTS,
    SUBSCORE_WEIGHTS,
)
from ..models import RawFeatures, ScoreRecord


def _clip(x: float, lo: float = 0.0, hi: float = 1.0) -> float:
    return max(lo, min(hi, x))


def _norm(x: float, lo: float, hi: float) -> float:
    """Linear scaling to 0..1, clamped."""
    if hi == lo:
        return 0.0
    return _clip((x - lo) / (hi - lo))


def _emo(rf: RawFeatures, *keys: str) -> float:
    """Sum the probability mass of named emotions in the 8-class distribution.

    Falls back to the folded 5-class dict if 8-class is empty (backward compat).
    """
    dist = rf.emotion_distribution_8 or rf.emotion_distribution
    return sum(dist.get(k, 0.0) for k in keys)


def _stress(rf: RawFeatures) -> float:
    """Stress = 0.25*(1-V) + 0.20*(B/60) + 0.20*N + 0.15*A + 0.20*(anger+fear+disgust+contempt)"""
    w = STRESS_WEIGHTS
    V_norm = _norm(rf.valence, *VALENCE_RANGE)
    B_norm = _clip(rf.blink_rate / 60.0)
    N = rf.negative_sentiment if rf.negative_sentiment is not None else 0.0
    A = _norm(rf.arousal, *AROUSAL_RANGE)
    emo_stress = _emo(rf, "anger", "fear", "disgust", "contempt")
    score = (
        w["valence_inv"] * (1.0 - V_norm)
        + w["blink_rate"] * B_norm
        + w["negative_sent"] * N
        + w["arousal"] * A
        + w["emo_stress"] * emo_stress
    )
    return 100.0 * _clip(score)


def _fatigue(rf: RawFeatures) -> float:
    """Fatigue = 0.30*(1-EAR) + 0.20*(B/60) + 0.20*D_blink + 0.15*(1-A) + 0.15*(sad+neutral)"""
    w = FATIGUE_WEIGHTS
    EAR = _norm(rf.ear_mean, *EAR_RANGE)
    B_norm = _clip(rf.blink_rate / 60.0)
    D_blink = _norm(rf.blink_duration_mean, *BLINK_DURATION_RANGE)
    A = _norm(rf.arousal, *AROUSAL_RANGE)
    emo_low = _emo(rf, "sad", "neutral")
    score = (
        w["ear_closed"] * (1.0 - EAR)
        + w["blink_rate"] * B_norm
        + w["blink_duration"] * D_blink
        + w["arousal_inv"] * (1.0 - A)
        + w["emo_low"] * emo_low
    )
    return 100.0 * _clip(score)


def _cognitive_load(rf: RawFeatures) -> float:
    """CogLoad = 0.30*C + 0.25*(1-S_norm) + 0.20*pause_proxy + 0.25*(neutral+surprise)"""
    w = COG_LOAD_WEIGHTS
    C = rf.cognitive_complexity if rf.cognitive_complexity is not None else 0.0
    S_norm = _norm(rf.speech_rate_wpm, *SPEECH_RATE_RANGE)
    pause_proxy = _clip(rf.pause_ratio)
    emo_cog = _emo(rf, "neutral", "surprise")
    score = (
        w["complexity"] * C
        + w["speech_slow"] * (1.0 - S_norm)
        + w["pause_proxy"] * pause_proxy
        + w["emo_cognitive"] * emo_cog
    )
    return 100.0 * _clip(score)


def _apathy(rf: RawFeatures) -> float:
    """Apathy = 0.40*neutral + 0.20*(1-happy) + 0.20*(1-|V_centered|) + 0.20*(1-A)

    V_centered = 2*V_norm - 1 in [-1,1]; |V_centered| = 1 when extreme, 0 when neutral.
    """
    w = APATHY_WEIGHTS
    neutral = _emo(rf, "neutral")
    happy = _emo(rf, "happy")
    V_norm = _norm(rf.valence, *VALENCE_RANGE)
    V_centered_abs = abs(2.0 * V_norm - 1.0)
    A = _norm(rf.arousal, *AROUSAL_RANGE)
    score = (
        w["neutral"] * neutral
        + w["no_happy"] * (1.0 - happy)
        + w["flat_valence"] * (1.0 - V_centered_abs)
        + w["arousal_inv"] * (1.0 - A)
    )
    return 100.0 * _clip(score)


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
