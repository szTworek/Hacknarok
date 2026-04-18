import random
import time
from typing import Optional


def analyze_text(transcript: Optional[str] = None) -> dict:
    """
    Zwraca sygnaly z modalnosci tekstowej (transkrypcji).

    TODO (hackathon): zastap mock prawdziwa analiza:
    - Whisper -> transkrypcja + timestampy -> pause_ratio, filler_count, speech_rate
    - MentalRoBERTa / XLM-R -> stress markers, sentiment

    Args:
        transcript: tekst transkrypcji (obecnie ignorowany)
    """
    time.sleep(random.uniform(0.8, 1.4))

    # TODO: replace with real model
    return {
        "pause_ratio": round(random.uniform(0.05, 0.35), 3),
        "filler_count": random.randint(0, 25),
        "stress_markers": round(random.uniform(0.0, 0.6), 3),
        "sentiment": round(random.uniform(-1.0, 1.0), 3),
    }
