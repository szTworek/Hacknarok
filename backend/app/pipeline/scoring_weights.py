"""
Stale progi i wagi dla scoring.py. Oddzielny plik zeby latwo tuningowac.

Zrodla (heurystyczne, hackathon):
- PERCLOS >0.3 = zmeczenie (Wierwille & Ellsworth, 1994)
- blink_rate: normal ~12-15/min, <8 = supresja uwagi, >20 = niepokoj
- jitter >0.0104% = patologia glosu, do 0.04 w stresie
- arousal/valence: GTZAN/RAVDESS scale 0..1
- speech rate: normalny wpm ~130-150
"""

# --- Normalizacja zakresow (lo, hi) ---
PERCLOS_RANGE = (0.1, 0.5)
BLINK_RATE_RANGE = (5.0, 20.0)
F0_VAR_RANGE = (5.0, 100.0)
AROUSAL_RANGE = (0.1, 1.0)
JITTER_RANGE = (0.003, 0.05)
STRESS_MARKERS_RANGE = (0.0, 0.7)
PAUSE_RATIO_RANGE = (0.03, 0.4)
FILLER_RANGE = (0, 30)
SPEECH_RATE_RANGE = (80.0, 190.0)
VALENCE_RANGE = (0.0, 1.0)
SENTIMENT_RANGE = (-1.0, 1.0)

# --- Wagi komponentow w kazdym sub-score (sumuja sie do 1.0) ---
FATIGUE_WEIGHTS = {
    "perclos": 0.5,
    "blink_rate": 0.3,
    "f0_variance": 0.2,
}

STRESS_WEIGHTS = {
    "arousal": 0.4,
    "jitter": 0.3,
    "stress_markers": 0.3,
}

COG_LOAD_WEIGHTS = {
    "pause_ratio": 0.4,
    "filler": 0.35,
    "speech_rate": 0.25,
}

APATHY_WEIGHTS = {
    "neutral": 0.4,
    "valence": 0.3,
    "sentiment": 0.3,
}

# --- Wagi sub-score w daily_score (sumuja sie do 1.0) ---
SUBSCORE_WEIGHTS = {
    "fatigue": 0.3,
    "stress": 0.3,
    "cognitive_load": 0.2,
    "apathy": 0.2,
}
