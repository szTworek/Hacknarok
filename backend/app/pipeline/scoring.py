"""
Scoring logic - aggregates raw features into interpretable scores.

REAL IMPLEMENTATION (not mocked) - uses hardcoded thresholds and weighted formulas.
This is production-ready logic that can be tuned but doesn't need replacement.
"""

from app.models import RawFeatures, ScoreRecord

# Normalization thresholds from literature (hardcoded constants)
# These define "normal" vs "concerning" ranges for each metric

# Video thresholds
PERCLOS_NORMAL = 0.20      # <20% eye closure is normal
PERCLOS_HIGH = 0.40        # >40% indicates high fatigue
BLINK_RATE_LOW = 10        # <10 blinks/min may indicate fatigue
BLINK_RATE_NORMAL = 15     # 15 blinks/min is typical

# Audio thresholds
JITTER_NORMAL = 0.005      # <0.5% is normal voice stability
JITTER_HIGH = 0.012        # >1.2% indicates stress/fatigue
SHIMMER_NORMAL = 0.03      # <3% is normal amplitude stability
SHIMMER_HIGH = 0.07        # >7% indicates vocal strain
F0_VAR_LOW = 20            # Low variance may indicate monotone/apathy
F0_VAR_NORMAL = 30         # Normal prosodic variation
SPEECH_RATE_LOW = 120      # <120 wpm may indicate cognitive load
SPEECH_RATE_NORMAL = 140   # 140 wpm is typical

# Text thresholds
PAUSE_RATIO_NORMAL = 0.25  # 25% pause time is normal
PAUSE_RATIO_HIGH = 0.40    # >40% indicates hesitation/cognitive load
FILLER_COUNT_NORMAL = 5    # 5 fillers in 2min is acceptable
FILLER_COUNT_HIGH = 12     # >12 indicates uncertainty/stress

# Sub-score weights (sum to 1.0 for each category)
FATIGUE_WEIGHTS = {
    "perclos": 0.45,
    "blink_rate": 0.30,
    "f0_variance": 0.25,
}

STRESS_WEIGHTS = {
    "arousal": 0.35,
    "jitter": 0.30,
    "stress_markers": 0.35,
}

COGNITIVE_LOAD_WEIGHTS = {
    "pause_ratio": 0.35,
    "filler_count": 0.30,
    "speech_rate": 0.35,
}

APATHY_WEIGHTS = {
    "emotion_neutral": 0.40,
    "valence": 0.35,
    "sentiment": 0.25,
}

# Daily score weights (sum to 1.0)
DAILY_SCORE_WEIGHTS = {
    "fatigue": 0.30,
    "stress": 0.30,
    "cognitive_load": 0.25,
    "apathy": 0.15,
}


def normalize(value: float, low: float, high: float, invert: bool = False) -> float:
    """
    Normalize value to 0-1 range using linear interpolation.
    
    Args:
        value: Raw value to normalize
        low: Lower threshold (maps to 0 or 1 depending on invert)
        high: Upper threshold (maps to 1 or 0 depending on invert)
        invert: If True, higher values are worse (map to 1)
        
    Returns:
        Normalized value clamped to [0, 1]
    """
    if low == high:
        return 0.5
    
    normalized = (value - low) / (high - low)
    normalized = max(0.0, min(1.0, normalized))  # Clamp to [0, 1]
    
    if invert:
        normalized = 1.0 - normalized
    
    return normalized


def compute_fatigue_score(raw: RawFeatures) -> int:
    """
    Compute fatigue score from video and audio features.
    
    Higher PERCLOS = more fatigue
    Lower blink rate = more fatigue
    Lower F0 variance = more fatigue (monotone voice)
    
    Returns:
        Fatigue score 0-100 (higher = more fatigued)
    """
    perclos_score = normalize(raw.perclos, PERCLOS_NORMAL, PERCLOS_HIGH, invert=False)
    blink_score = normalize(raw.blink_rate, BLINK_RATE_LOW, BLINK_RATE_NORMAL, invert=True)
    f0_score = normalize(raw.f0_variance, F0_VAR_LOW, F0_VAR_NORMAL, invert=True)
    
    weighted_sum = (
        perclos_score * FATIGUE_WEIGHTS["perclos"] +
        blink_score * FATIGUE_WEIGHTS["blink_rate"] +
        f0_score * FATIGUE_WEIGHTS["f0_variance"]
    )
    
    return round(weighted_sum * 100)


def compute_stress_score(raw: RawFeatures) -> int:
    """
    Compute stress score from audio and text features.
    
    Higher arousal = more stress
    Higher jitter = more stress
    Higher stress markers = more stress
    
    Returns:
        Stress score 0-100 (higher = more stressed)
    """
    arousal_score = normalize(raw.arousal, 0.3, 0.8, invert=False)
    jitter_score = normalize(raw.jitter, JITTER_NORMAL, JITTER_HIGH, invert=False)
    markers_score = raw.stress_markers  # Already 0-1
    
    weighted_sum = (
        arousal_score * STRESS_WEIGHTS["arousal"] +
        jitter_score * STRESS_WEIGHTS["jitter"] +
        markers_score * STRESS_WEIGHTS["stress_markers"]
    )
    
    return round(weighted_sum * 100)


def compute_cognitive_load_score(raw: RawFeatures) -> int:
    """
    Compute cognitive load score from text features.
    
    Higher pause ratio = more cognitive load
    More fillers = more cognitive load
    Lower speech rate = more cognitive load
    
    Returns:
        Cognitive load score 0-100 (higher = more loaded)
    """
    pause_score = normalize(raw.pause_ratio, PAUSE_RATIO_NORMAL, PAUSE_RATIO_HIGH, invert=False)
    filler_score = normalize(raw.filler_count, FILLER_COUNT_NORMAL, FILLER_COUNT_HIGH, invert=False)
    speech_score = normalize(raw.speech_rate_wpm, SPEECH_RATE_LOW, SPEECH_RATE_NORMAL, invert=True)
    
    weighted_sum = (
        pause_score * COGNITIVE_LOAD_WEIGHTS["pause_ratio"] +
        filler_score * COGNITIVE_LOAD_WEIGHTS["filler_count"] +
        speech_score * COGNITIVE_LOAD_WEIGHTS["speech_rate"]
    )
    
    return round(weighted_sum * 100)


def compute_apathy_score(raw: RawFeatures) -> int:
    """
    Compute apathy score from emotion, valence, and sentiment.
    
    Higher neutral emotion = more apathy
    Lower valence = more apathy (negative affect)
    Lower sentiment = more apathy
    
    Returns:
        Apathy score 0-100 (higher = more apathetic)
    """
    neutral_ratio = raw.emotion_distribution.get("neutral", 0.5)
    neutral_score = normalize(neutral_ratio, 0.3, 0.7, invert=False)
    
    # Valence: -1 to 1, lower is worse
    valence_score = normalize(raw.valence, -0.5, 0.5, invert=True)
    
    # Sentiment: -1 to 1, lower is worse
    sentiment_score = normalize(raw.sentiment, -0.5, 0.5, invert=True)
    
    weighted_sum = (
        neutral_score * APATHY_WEIGHTS["emotion_neutral"] +
        valence_score * APATHY_WEIGHTS["valence"] +
        sentiment_score * APATHY_WEIGHTS["sentiment"]
    )
    
    return round(weighted_sum * 100)


def compute_daily_score(fatigue: int, stress: int, cognitive_load: int, apathy: int) -> int:
    """
    Compute overall daily score from sub-scores.
    
    Formula: 100 - weighted_average(sub_scores)
    Higher daily score = better state (100 = perfect, 0 = worst)
    
    Args:
        fatigue: Fatigue score 0-100
        stress: Stress score 0-100
        cognitive_load: Cognitive load score 0-100
        apathy: Apathy score 0-100
        
    Returns:
        Daily score 0-100 (higher = better)
    """
    weighted_avg = (
        fatigue * DAILY_SCORE_WEIGHTS["fatigue"] +
        stress * DAILY_SCORE_WEIGHTS["stress"] +
        cognitive_load * DAILY_SCORE_WEIGHTS["cognitive_load"] +
        apathy * DAILY_SCORE_WEIGHTS["apathy"]
    )
    
    # Invert: lower sub-scores = higher daily score
    daily_score = 100 - weighted_avg
    
    return round(max(0, min(100, daily_score)))


def aggregate(raw_features: RawFeatures, date: str) -> ScoreRecord:
    """
    Aggregate raw features into a complete score record.
    
    This is the main entry point for the scoring system.
    
    Args:
        raw_features: RawFeatures object with all extracted signals
        date: Date string in YYYY-MM-DD format
        
    Returns:
        Complete ScoreRecord with all scores
    """
    fatigue = compute_fatigue_score(raw_features)
    stress = compute_stress_score(raw_features)
    cognitive_load = compute_cognitive_load_score(raw_features)
    apathy = compute_apathy_score(raw_features)
    
    daily_score = compute_daily_score(fatigue, stress, cognitive_load, apathy)
    
    return ScoreRecord(
        date=date,
        daily_score=daily_score,
        fatigue=fatigue,
        stress=stress,
        cognitive_load=cognitive_load,
        apathy=apathy,
        raw_features=raw_features,
    )

 
