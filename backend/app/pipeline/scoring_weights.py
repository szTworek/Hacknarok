"""Progi i wagi dla scoring.py.

Wzory i wagi pochodzą z `backend/heuristic.py` z gałęzi `multimodal_features`
(psychologiczne konstrukty: Stress, Fatigue, Cognitive Load, Apathy).

Zakresy normalizacji oparte na literaturze:
- PERCLOS >0.3 = zmeczenie (Wierwille & Ellsworth, 1994)
- blink_rate: normalny ~12-15/min, <8 = supresja uwagi, >20 = niepokoj
- EAR threshold=0.20 (MediaPipe default)
- jitter >0.0104% = patologia glosu, do 0.04 w stresie
- arousal/valence: 0..1
- speech rate: normalny ~130-150 wpm, 0..150 do normalizacji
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
SPEECH_RATE_RANGE = (0.0, 150.0)  # wg multimodal: S_norm = clip(S / 150, 0, 1)
VALENCE_RANGE = (0.0, 1.0)
SENTIMENT_RANGE = (-1.0, 1.0)
EAR_RANGE = (0.0, 0.4)  # EAR_norm = clip(ear / 0.4, 0, 1) — 0.4 to typowy max EAR
BLINK_DURATION_RANGE = (0.0, 0.5)  # mikrosen: >0.5 s closed = wysokie fatigue
N_RANGE = (0.0, 1.0)  # Gemini już zwraca w [0,1]
C_RANGE = (0.0, 1.0)

# --- Wagi komponentow w kazdym sub-score (sumuja sie do 1.0) ---
# Wzor: Stress = 0.25*(1-V) + 0.20*(B/60) + 0.20*N + 0.15*A + 0.20*emo_stress
STRESS_WEIGHTS = {
    "valence_inv": 0.25,     # 1 - V_norm (V w [0,1])
    "blink_rate": 0.20,      # B / 60 — znormalizowane do rzędu 0..1
    "negative_sent": 0.20,   # N z Gemini
    "arousal": 0.15,         # A
    "emo_stress": 0.20,      # anger + fear + disgust + contempt
}

# Wzor: Fatigue = 0.30*(1-EAR) + 0.20*(B/60) + 0.20*D_blink + 0.15*(1-A) + 0.15*emo_low
FATIGUE_WEIGHTS = {
    "ear_closed": 0.30,      # 1 - EAR_norm
    "blink_rate": 0.20,      # B / 60
    "blink_duration": 0.20,  # D_blink (mean, clamp na BLINK_DURATION_RANGE)
    "arousal_inv": 0.15,     # 1 - A
    "emo_low": 0.15,         # sad + neutral
}

# Wzor: CognitiveLoad = 0.30*C + 0.25*(1-S_norm) + 0.20*pause_proxy + 0.25*emo_cognitive
COG_LOAD_WEIGHTS = {
    "complexity": 0.30,      # C z Gemini
    "speech_slow": 0.25,     # 1 - S_norm (powolna mowa = wieksze obciazenie)
    "pause_proxy": 0.20,     # pause_ratio jako proxy (multimodal uzyl 0.2 stalej)
    "emo_cognitive": 0.25,   # neutral + surprise (skupienie + przetwarzanie)
}

# Wzor: Apathy = 0.40*neutral + 0.20*(1-happy) + 0.20*(1-|V|) + 0.20*(1-A)
APATHY_WEIGHTS = {
    "neutral": 0.40,         # bezposrednio share neutral
    "no_happy": 0.20,        # 1 - happy
    "flat_valence": 0.20,    # 1 - |V_centered|  (V_centered = 2V-1 in [-1,1])
    "arousal_inv": 0.20,     # 1 - A
}

# --- Wagi sub-score w daily_score (sumuja sie do 1.0) ---
SUBSCORE_WEIGHTS = {
    "fatigue": 0.3,
    "stress": 0.3,
    "cognitive_load": 0.2,
    "apathy": 0.2,
}
