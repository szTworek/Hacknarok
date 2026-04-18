"""
Video modality analysis - extracts visual signals from video frames.

MOCK IMPLEMENTATION for hackathon skeleton.
Returns realistic random values to simulate real analysis.
"""

import random
import time


def _random_distribution(keys: list[str]) -> dict[str, float]:
    """Generate random probability distribution that sums to 1.0."""
    values = [random.random() for _ in keys]
    total = sum(values)
    return {k: round(v / total, 3) for k, v in zip(keys, values)}


def analyze_video(frames_dir: str | None = None) -> dict:
    """
    Analyze video frames to extract visual signals.
    
    TODO (hackathon): Replace mock with real implementation:
    - Use MediaPipe Face Mesh to detect facial landmarks
    - Calculate Eye Aspect Ratio (EAR) from landmarks
    - Compute PERCLOS (percentage of time eyes closed) from EAR time series
    - Count blinks from EAR peaks
    - Use DeepFace or similar to extract emotion distribution
    
    Expected input:
        frames_dir: Path to directory containing extracted frames at 5 FPS
        
    Expected output:
        dict with keys: perclos, blink_rate, emotion_distribution
    
    Args:
        frames_dir: Path to extracted video frames (currently ignored in mock)
        
    Returns:
        Dictionary with video analysis results
    """
    # TODO: replace with real model
    # Simulate processing time
    time.sleep(1.5)
    
    # Return realistic mock values
    return {
        "perclos": round(random.uniform(0.15, 0.45), 3),  # 15-45% eye closure
        "blink_rate": round(random.uniform(6, 18), 1),     # 6-18 blinks/min
        "emotion_distribution": _random_distribution(
            ["neutral", "sad", "fear", "anger", "happy"]
        ),
    }

 
