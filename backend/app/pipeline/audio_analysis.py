import random
import time
from typing import Optional


def analyze_audio(audio_path: Optional[str] = None) -> dict:
    """
    Zwraca sygnaly z modalnosci audio.

    TODO (hackathon): zastap mock prawdziwa analiza:
    - Librosa -> jitter, shimmer, F0 variance, speech rate
    - Wav2Vec2 / opensmile -> arousal, valence

    Args:
        audio_path: sciezka do pliku audio (obecnie ignorowana)
    """
    time.sleep(random.uniform(1.0, 1.5))

    # TODO: replace with real model
    return {
        "jitter": round(random.uniform(0.005, 0.04), 4),
        "shimmer": round(random.uniform(0.02, 0.08), 4),
        "f0_variance": round(random.uniform(10, 80), 2),
        "speech_rate_wpm": round(random.uniform(90, 180), 1),
        "arousal": round(random.uniform(0.2, 0.9), 3),
        "valence": round(random.uniform(0.1, 0.8), 3),
    }
