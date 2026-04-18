"""
Text modality analysis - extracts linguistic and semantic features.

MOCK IMPLEMENTATION for hackathon skeleton.
Returns realistic random values to simulate real analysis.
"""

import random
import time


def analyze_text(transcript: str | None = None) -> dict:
    """
    Analyze transcribed speech to extract linguistic features.
    
    TODO (hackathon): Replace mock with real implementation:
    - Use OpenAI Whisper to transcribe audio to text
    - Analyze transcript for:
      * Pause ratio: ratio of silence/pause time to speech time
      * Filler count: count of "um", "uh", "like", "you know", etc.
      * Stress markers: linguistic indicators of stress/anxiety
        (e.g., negative words, uncertainty markers, repetitions)
    - Use MentalRoBERTa or similar sentiment model for:
      * Overall sentiment score (-1 to 1)
    
    Expected input:
        transcript: Transcribed text from audio
        
    Expected output:
        dict with keys: pause_ratio, filler_count, stress_markers, sentiment
    
    Args:
        transcript: Text transcript (currently ignored in mock)
        
    Returns:
        Dictionary with text analysis results
    """
    # TODO: replace with real model
    # Simulate processing time
    time.sleep(1.2)
    
    # Return realistic mock values
    return {
        "pause_ratio": round(random.uniform(0.15, 0.45), 2),   # 15-45% pause time
        "filler_count": random.randint(2, 15),                 # filler words in 2min
        "stress_markers": round(random.uniform(0.1, 0.6), 2),  # 0-1 scale
        "sentiment": round(random.uniform(-0.4, 0.6), 2),      # -1 to 1 scale
    }

 
