import random
import time
from typing import Optional


def _random_distribution(labels: list[str]) -> dict[str, float]:
    raw = [random.random() for _ in labels]
    total = sum(raw) or 1.0
    return {label: round(v / total, 3) for label, v in zip(labels, raw)}


def analyze_video(frames_dir: Optional[str] = None) -> dict:
    """
    Zwraca sygnaly z modalnosci wideo.

    TODO (hackathon): zastap mock prawdziwa analiza:
    - MediaPipe Face Mesh -> EAR -> PERCLOS + blink rate
    - DeepFace -> emotion distribution

    Args:
        frames_dir: sciezka do folderu z klatkami @ 5 FPS (obecnie ignorowana)
    """
    time.sleep(random.uniform(1.0, 1.8))

    # TODO: replace with real model
    return {
        "perclos": round(random.uniform(0.15, 0.45), 3),
        "blink_rate": round(random.uniform(6, 18), 1),
        "emotion_distribution": _random_distribution(
            ["neutral", "sad", "fear", "anger", "happy"]
        ),
    }
